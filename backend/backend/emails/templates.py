"""
HTML builders for each transactional email. Keep copy short and generic here;
customise per product. Every builder returns (subject, html).
"""
from .base import shell


def _greeting(first_name: str | None) -> str:
    return f"Hi {first_name}," if first_name else "Hi,"


def welcome(first_name: str | None):
    subject = "Welcome aboard 🎉"
    body = (
        f"{_greeting(first_name)}<br><br>"
        "Thanks for creating your account. You're all set to get started."
    )
    return subject, shell("Welcome", body, "Open the app", FRONTEND_CTA())


def confirm(link: str):
    subject = "Confirm your email"
    body = (
        "Please confirm your email address to secure your account. "
        "This link expires in 24 hours."
    )
    return subject, shell("Confirm your email", body, "Confirm email", link)


def reset(link: str):
    subject = "Reset your password"
    body = (
        "We received a request to reset your password. "
        "This link expires in 1 hour. If you didn't request it, ignore this email."
    )
    return subject, shell("Reset your password", body, "Reset password", link)


def payment_success(plan: str):
    subject = "Your subscription is active"
    body = (
        f"Your <strong>{plan}</strong> subscription is now active. "
        "Thanks for your support — enjoy full access."
    )
    return subject, shell("Subscription active", body, "Open the app", FRONTEND_CTA())


def subscription_cancelled():
    subject = "Subscription cancellation scheduled"
    body = (
        "Your subscription is scheduled to cancel at the end of the current period. "
        "You keep full access until then."
    )
    return subject, shell("Cancellation scheduled", body, "Manage subscription", FRONTEND_CTA("/app?profile=1"))


def FRONTEND_CTA(path: str = "/app") -> str:
    from .base import FRONTEND_URL
    return f"{FRONTEND_URL}{path}"
