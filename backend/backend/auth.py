"""
Authentication & account lifecycle.

Provides:
  - password hashing (bcrypt) and JWT creation/decoding
  - single active session per user (sessions table + 5s heartbeat on the frontend)
  - register / login / logout / me / heartbeat / profile
  - email confirmation (soft) + password reset (hashed tokens)
  - dependency guards: get_current_user, require_admin, check_user_can_process

Roles (see DATABASE.md):
  free      -> signed up, no active plan        (blocked by the licence wall)
  trial     -> time-limited access until trial_ends_at
  pro       -> paid subscriber                  (full access)
  admin     -> internal, full access + admin endpoints
  expired   -> former trial/paid, access ended  (blocked)
"""
import os
import jwt
import bcrypt
import secrets
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, HTTPException, Depends, Request, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr

from .database import get_db
from .limiter import limiter
from .emails.senders import (
    send_welcome_email,
    send_confirmation_email,
    send_password_reset_email,
)

router = APIRouter(prefix="/auth", tags=["auth"])
security = HTTPBearer(auto_error=False)

JWT_SECRET = os.environ.get("JWT_SECRET", "change-me-in-prod")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_DAYS = 30
API_KEY = os.environ.get("API_KEY")
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5173")

# Roles allowed to use paid/processing features.
PROCESSING_ROLES = {"trial", "pro", "admin"}
# Roles whose access is blocked by the licence wall.
BLOCKED_ROLES = {"free", "expired"}
# How long a session can be idle before login no longer reports a conflict.
SESSION_CONFLICT_WINDOW_HOURS = 4


# ===================== models =====================

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None


class LoginRequest(BaseModel):
    identifier: str  # email (kept generic so you can add username login later)
    password: str


class ProfileRequest(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    password: str


# ===================== password + jwt + token helpers =====================

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), password_hash.encode())
    except ValueError:
        return False


def create_jwt(user_id: str) -> str:
    payload = {
        "sub": str(user_id),
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(days=JWT_EXPIRY_DAYS),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_jwt(token: str) -> dict:
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])


def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def _public_user(user: dict) -> dict:
    """Strip secrets before returning a user to the client."""
    return {
        "id": str(user["id"]),
        "email": user["email"],
        "role": user["role"],
        "first_name": user.get("first_name"),
        "last_name": user.get("last_name"),
        "email_confirmed": user.get("email_confirmed", False),
        "trial_ends_at": user["trial_ends_at"].isoformat() if user.get("trial_ends_at") else None,
    }


# ===================== sessions (single-session enforcement) =====================

def create_session(user_id: str, token: str) -> None:
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO sessions (user_id, token_hash) VALUES (%s, %s)",
                (user_id, _sha256(token)),
            )


def revoke_user_sessions(user_id: str, reason: str) -> None:
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE sessions SET revoked = TRUE, revoked_reason = %s "
                "WHERE user_id = %s AND revoked = FALSE",
                (reason, user_id),
            )


# ===================== current-user dependencies =====================

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> dict:
    """Validate the JWT + active session, update last_seen, return the user dict."""
    if not credentials:
        raise HTTPException(status_code=401, detail="Non authentifié")
    token = credentials.credentials
    try:
        user_id = decode_jwt(token)["sub"]
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expiré")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token invalide")

    token_hash = _sha256(token)
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT revoked FROM sessions WHERE token_hash = %s", (token_hash,)
            )
            session = cur.fetchone()
            if not session or session["revoked"]:
                raise HTTPException(status_code=401, detail="SESSION_REVOKED")
            cur.execute(
                "UPDATE sessions SET last_seen = NOW() WHERE token_hash = %s",
                (token_hash,),
            )
            cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            user = cur.fetchone()
            if not user:
                raise HTTPException(status_code=401, detail="Utilisateur introuvable")

    return _sync_trial_status(user)


def require_admin(user: dict = Depends(get_current_user)) -> dict:
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Accès réservé aux administrateurs")
    return user


def check_user_can_process(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> Optional[dict]:
    """
    Guard for feature endpoints. A valid API key bypasses role checks (tooling).
    Otherwise a valid JWT with an allowed role is required.
    """
    if credentials and API_KEY and credentials.credentials == API_KEY:
        return None  # internal/server caller
    user = get_current_user(credentials)
    if user["role"] in BLOCKED_ROLES or user["role"] not in PROCESSING_ROLES:
        raise HTTPException(status_code=402, detail="LICENCE_REQUIRED")
    return user


def _sync_trial_status(user: dict) -> dict:
    """Demote an expired trial to `expired` on read."""
    if user["role"] == "trial" and user.get("trial_ends_at"):
        if user["trial_ends_at"] < datetime.now(timezone.utc):
            with get_db() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "UPDATE users SET role = 'expired' WHERE id = %s", (user["id"],)
                    )
            user["role"] = "expired"
    return user


# ===================== routes =====================

@router.post("/register")
def register(data: RegisterRequest):
    email = data.email.lower().strip()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE email = %s", (email,))
            if cur.fetchone():
                raise HTTPException(status_code=409, detail="Email déjà utilisé")
            cur.execute(
                """
                INSERT INTO users (email, password_hash, first_name, last_name, role)
                VALUES (%s, %s, %s, %s, 'free')
                RETURNING *
                """,
                (email, hash_password(data.password), data.first_name, data.last_name),
            )
            user = cur.fetchone()

    token = create_jwt(user["id"])
    create_session(user["id"], token)
    _issue_confirmation_email(user)
    _safe_send(send_welcome_email, user["email"], user.get("first_name"))
    return {"token": token, "user": _public_user(user)}


@router.post("/login")
@limiter.limit("5/minute")
def login(data: LoginRequest, request: Request, force: bool = Query(False)):
    identifier = data.identifier.lower().strip()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE email = %s", (identifier,))
            user = cur.fetchone()
            if not user or not verify_password(data.password, user["password_hash"]):
                raise HTTPException(status_code=401, detail="Identifiants invalides")

            # Single-session: detect a recently active session.
            cur.execute(
                """
                SELECT last_seen FROM sessions
                WHERE user_id = %s AND revoked = FALSE
                  AND last_seen > NOW() - INTERVAL '%s hours'
                ORDER BY last_seen DESC LIMIT 1
                """,
                (user["id"], SESSION_CONFLICT_WINDOW_HOURS),
            )
            active = cur.fetchone()

    if active and not force:
        return {"conflict": True, "last_seen": active["last_seen"].isoformat()}

    revoke_user_sessions(user["id"], "new_login")
    token = create_jwt(user["id"])
    create_session(user["id"], token)
    return {"token": token, "user": _public_user(_sync_trial_status(user))}


@router.get("/me")
def me(user: dict = Depends(get_current_user)):
    return {"user": _public_user(user)}


@router.get("/heartbeat")
def heartbeat(user: dict = Depends(get_current_user)):
    # get_current_user already validated the session and bumped last_seen.
    return {"ok": True, "role": user["role"]}


@router.post("/logout")
def logout(user: dict = Depends(get_current_user)):
    revoke_user_sessions(user["id"], "logout")
    return {"ok": True}


@router.post("/profile")
def update_profile(data: ProfileRequest, user: dict = Depends(get_current_user)):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE users SET first_name = %s, last_name = %s, updated_at = NOW() "
                "WHERE id = %s RETURNING *",
                (data.first_name, data.last_name, user["id"]),
            )
            updated = cur.fetchone()
    return {"user": _public_user(updated)}


# ---- email confirmation (soft: surfaced in UI, does not block access) ----

def _issue_confirmation_email(user: dict) -> None:
    token = secrets.token_urlsafe(32)
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO email_confirmation_tokens (user_id, token, expires_at) "
                "VALUES (%s, %s, NOW() + INTERVAL '24 hours')",
                (user["id"], token),
            )
    link = f"{FRONTEND_URL}/confirm-email?token={token}"
    _safe_send(send_confirmation_email, user["email"], link)


@router.post("/confirm-email")
def confirm_email(token: str = Query(...)):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT user_id FROM email_confirmation_tokens "
                "WHERE token = %s AND used_at IS NULL AND expires_at > NOW()",
                (token,),
            )
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=400, detail="Lien invalide ou expiré")
            cur.execute("UPDATE users SET email_confirmed = TRUE WHERE id = %s", (row["user_id"],))
            cur.execute("UPDATE email_confirmation_tokens SET used_at = NOW() WHERE token = %s", (token,))
    return {"ok": True}


@router.post("/resend-confirmation")
def resend_confirmation(user: dict = Depends(get_current_user)):
    if user.get("email_confirmed"):
        return {"ok": True, "already_confirmed": True}
    _issue_confirmation_email(user)
    return {"ok": True}


# ---- password reset (tokens hashed at rest) ----

@router.post("/forgot-password")
@limiter.limit("3/minute")
def forgot_password(data: ForgotPasswordRequest, request: Request):
    email = data.email.lower().strip()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cur.fetchone()
            if user:
                raw = secrets.token_urlsafe(32)
                cur.execute(
                    "INSERT INTO password_reset_tokens (user_id, token_hash, expires_at) "
                    "VALUES (%s, %s, NOW() + INTERVAL '1 hour')",
                    (user["id"], _sha256(raw)),
                )
                link = f"{FRONTEND_URL}/reset-password?token={raw}"
                _safe_send(send_password_reset_email, user["email"], link)
    # Always return ok so the endpoint cannot be used to enumerate accounts.
    return {"ok": True}


@router.post("/reset-password")
@limiter.limit("5/minute")
def reset_password(data: ResetPasswordRequest, request: Request):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT user_id FROM password_reset_tokens "
                "WHERE token_hash = %s AND used_at IS NULL AND expires_at > NOW()",
                (_sha256(data.token),),
            )
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=400, detail="Lien invalide ou expiré")
            cur.execute(
                "UPDATE users SET password_hash = %s, updated_at = NOW() WHERE id = %s",
                (hash_password(data.password), row["user_id"]),
            )
            cur.execute("UPDATE password_reset_tokens SET used_at = NOW() WHERE token_hash = %s", (_sha256(data.token),))
    # Force re-login everywhere after a password change.
    revoke_user_sessions(row["user_id"], "password_reset")
    return {"ok": True}


def _safe_send(fn, *args) -> None:
    """Never let an email provider hiccup break an auth flow."""
    try:
        fn(*args)
    except Exception as exc:  # noqa: BLE001
        print(f"[email] send failed via {getattr(fn, '__name__', fn)}: {exc}")
