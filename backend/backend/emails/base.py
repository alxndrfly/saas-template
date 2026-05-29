"""
Email base layer: a shared HTML shell + a single `send_email()` helper around
Resend. Templates build the inner HTML; senders call `send_email()`.

Swap the provider here if you ever move off Resend — nothing else needs to change.
"""
import os
import resend

RESEND_API_KEY = os.environ.get("RESEND_API_KEY")
EMAIL_FROM = os.environ.get("EMAIL_FROM", "onboarding@example.com")
EMAIL_FROM_NAME = os.environ.get("EMAIL_FROM_NAME", "Your SaaS")
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5173")

# Brand accent — change to match your product.
BRAND_COLOR = "#2563eb"

if RESEND_API_KEY:
    resend.api_key = RESEND_API_KEY


def shell(title: str, body_html: str, cta_label: str = "", cta_url: str = "") -> str:
    """Wrap inner HTML in a simple, email-client-safe responsive shell."""
    button = ""
    if cta_label and cta_url:
        button = f"""
        <tr><td style="padding:8px 0 24px 0;">
          <a href="{cta_url}" style="background:{BRAND_COLOR};color:#ffffff;
             text-decoration:none;padding:12px 24px;border-radius:6px;
             display:inline-block;font-weight:600;">{cta_label}</a>
        </td></tr>"""
    return f"""\
<!doctype html>
<html><body style="margin:0;background:#f5f5f4;font-family:Inter,Arial,sans-serif;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f5f5f4;padding:32px 0;">
    <tr><td align="center">
      <table role="presentation" width="480" cellpadding="0" cellspacing="0"
             style="background:#ffffff;border-radius:8px;padding:32px;text-align:left;">
        <tr><td style="font-size:20px;font-weight:700;color:#111827;padding-bottom:16px;">
          {EMAIL_FROM_NAME}
        </td></tr>
        <tr><td style="font-size:18px;font-weight:600;color:#111827;padding-bottom:12px;">{title}</td></tr>
        <tr><td style="font-size:15px;color:#374151;line-height:1.6;">{body_html}</td></tr>
        {button}
        <tr><td style="font-size:12px;color:#9ca3af;padding-top:24px;border-top:1px solid #eee;">
          {EMAIL_FROM_NAME} · <a href="{FRONTEND_URL}" style="color:#9ca3af;">{FRONTEND_URL}</a>
        </td></tr>
      </table>
    </td></tr>
  </table>
</body></html>"""


def send_email(to: str, subject: str, html: str) -> dict:
    """Send one email through Resend. Raises on provider error."""
    if not RESEND_API_KEY:
        # In dev without a key, log instead of failing the calling flow.
        print(f"[email:dev] to={to} subject={subject!r} (no RESEND_API_KEY set)")
        return {"id": "dev-noop"}
    return resend.Emails.send({
        "from": f"{EMAIL_FROM_NAME} <{EMAIL_FROM}>",
        "to": [to],
        "subject": subject,
        "html": html,
    })
