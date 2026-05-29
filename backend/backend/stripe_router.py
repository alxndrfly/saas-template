"""
Stripe billing — single "Pro" subscription plan.

Routes:
  POST /stripe/checkout   -> create a Checkout Session for the Pro price
  POST /stripe/portal     -> open the Stripe Customer Portal
  GET  /stripe/status     -> current subscription state for the logged-in user
  POST /stripe/webhook    -> verified Stripe events (keeps DB + roles in sync)

Model: one price (STRIPE_PRICE_PRO). A user with an active/trialing subscription
gets role `pro`; cancellation/non-payment downgrades them to `expired`.
Extend toward seats/tiers later if you need them — see the original app's
STRIPE.md for a richer reference.
"""
import os

import stripe
from fastapi import APIRouter, Depends, HTTPException, Request

from .auth import get_current_user
from .database import get_db
from .emails.senders import send_payment_success_email, send_subscription_cancelled_email

stripe.api_key = os.environ.get("STRIPE_SECRET_KEY")
STRIPE_WEBHOOK_SECRET = os.environ.get("STRIPE_WEBHOOK_SECRET")
STRIPE_PRICE_PRO = os.environ.get("STRIPE_PRICE_PRO")
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5173")

# Roles the billing sync must never overwrite.
PRESERVED_ROLES = {"admin"}

router = APIRouter(prefix="/stripe", tags=["stripe"])


def _get_or_create_customer(user: dict) -> str:
    if user.get("stripe_customer_id"):
        return user["stripe_customer_id"]
    customer = stripe.Customer.create(
        email=user["email"],
        metadata={"user_id": str(user["id"])},
    )
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE users SET stripe_customer_id = %s WHERE id = %s",
                (customer.id, user["id"]),
            )
    return customer.id


@router.post("/checkout")
def create_checkout(user: dict = Depends(get_current_user)):
    if not STRIPE_PRICE_PRO:
        raise HTTPException(status_code=500, detail="STRIPE_PRICE_PRO non configuré")

    # Block a second subscription if one is already active.
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM subscriptions WHERE user_id = %s "
                "AND status IN ('active','trialing','past_due')",
                (user["id"],),
            )
            if cur.fetchone():
                raise HTTPException(status_code=409, detail="Abonnement déjà actif")

    customer_id = _get_or_create_customer(user)
    session = stripe.checkout.Session.create(
        mode="subscription",
        customer=customer_id,
        line_items=[{"price": STRIPE_PRICE_PRO, "quantity": 1}],
        success_url=f"{FRONTEND_URL}/paiement-succes",
        cancel_url=f"{FRONTEND_URL}/app",
        allow_promotion_codes=True,
    )
    return {"url": session.url}


@router.post("/portal")
def customer_portal(user: dict = Depends(get_current_user)):
    if not user.get("stripe_customer_id"):
        raise HTTPException(status_code=400, detail="Aucun client Stripe")
    session = stripe.billing_portal.Session.create(
        customer=user["stripe_customer_id"],
        return_url=f"{FRONTEND_URL}/app?profile=1",
    )
    return {"url": session.url}


@router.get("/status")
def subscription_status(user: dict = Depends(get_current_user)):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT status, current_period_end, cancel_at_period_end "
                "FROM subscriptions WHERE user_id = %s "
                "ORDER BY updated_at DESC LIMIT 1",
                (user["id"],),
            )
            sub = cur.fetchone()
    if not sub:
        return {"active": False, "role": user["role"]}
    return {
        "active": sub["status"] in ("active", "trialing"),
        "role": user["role"],
        "status": sub["status"],
        "current_period_end": sub["current_period_end"].isoformat() if sub["current_period_end"] else None,
        "cancel_at_period_end": sub["cancel_at_period_end"],
    }


@router.post("/webhook")
async def webhook(request: Request):
    payload = await request.body()
    sig = request.headers.get("stripe-signature", "")
    try:
        event = stripe.Webhook.construct_event(payload, sig, STRIPE_WEBHOOK_SECRET)
    except Exception:
        raise HTTPException(status_code=400, detail="Signature webhook invalide")

    etype = event["type"]
    obj = event["data"]["object"]

    if etype in ("customer.subscription.created", "customer.subscription.updated",
                 "checkout.session.completed", "invoice.paid"):
        _sync_subscription_for_customer(obj.get("customer"))
    elif etype in ("customer.subscription.deleted", "invoice.payment_failed"):
        _sync_subscription_for_customer(obj.get("customer"))

    return {"received": True}


def _sync_subscription_for_customer(customer_id: str | None) -> None:
    """Pull the customer's current subscription from Stripe and mirror it locally."""
    if not customer_id:
        return
    subs = stripe.Subscription.list(customer=customer_id, status="all", limit=1)
    if not subs.data:
        return
    sub = subs.data[0]

    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, role, email FROM users WHERE stripe_customer_id = %s", (customer_id,))
            user = cur.fetchone()
            if not user:
                return

            period_end = sub.get("current_period_end")
            cur.execute(
                """
                INSERT INTO subscriptions
                    (user_id, stripe_subscription_id, stripe_price_id, status,
                     current_period_end, cancel_at_period_end, updated_at)
                VALUES (%s, %s, %s, %s, to_timestamp(%s), %s, NOW())
                ON CONFLICT (stripe_subscription_id) DO UPDATE SET
                    status = EXCLUDED.status,
                    current_period_end = EXCLUDED.current_period_end,
                    cancel_at_period_end = EXCLUDED.cancel_at_period_end,
                    updated_at = NOW()
                """,
                (
                    user["id"], sub["id"],
                    sub["items"]["data"][0]["price"]["id"],
                    sub["status"],
                    period_end,
                    sub.get("cancel_at_period_end", False),
                ),
            )

            # Recompute role (never touch preserved roles like admin).
            if user["role"] not in PRESERVED_ROLES:
                new_role = "pro" if sub["status"] in ("active", "trialing") else "expired"
                cur.execute("UPDATE users SET role = %s WHERE id = %s", (new_role, user["id"]))

    # Fire-and-forget notification emails.
    try:
        if sub["status"] in ("active", "trialing") and not sub.get("cancel_at_period_end"):
            send_payment_success_email(user["email"], "Pro")
        elif sub.get("cancel_at_period_end"):
            send_subscription_cancelled_email(user["email"])
    except Exception as exc:  # noqa: BLE001
        print(f"[stripe] notification email failed: {exc}")
