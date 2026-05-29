"""
Public email send functions. Import these from anywhere in the backend.
Each one builds a template then sends it. Keep signatures stable so callers
(auth.py, stripe_router.py) don't need to change when you tweak copy.
"""
from . import templates
from .base import send_email


def send_welcome_email(to: str, first_name: str | None = None):
    subject, html = templates.welcome(first_name)
    return send_email(to, subject, html)


def send_confirmation_email(to: str, link: str):
    subject, html = templates.confirm(link)
    return send_email(to, subject, html)


def send_password_reset_email(to: str, link: str):
    subject, html = templates.reset(link)
    return send_email(to, subject, html)


def send_payment_success_email(to: str, plan: str = "Pro"):
    subject, html = templates.payment_success(plan)
    return send_email(to, subject, html)


def send_subscription_cancelled_email(to: str):
    subject, html = templates.subscription_cancelled()
    return send_email(to, subject, html)
