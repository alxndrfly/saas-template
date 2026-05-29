# Stripe & Licensing

One flat **Pro** subscription. Router: `backend/stripe_router.py`.

## Roles & access

| Role | Access |
| --- | --- |
| `free` | blocked by the licence wall |
| `trial` | full access until `trial_ends_at` (set this however you grant trials) |
| `pro` | full access (active/trialing subscription) |
| `expired` | blocked (former trial/paid) |
| `admin` | full access; never overwritten by billing sync |

`check_user_can_process` (backend) and `LicenseWall.tsx` (frontend) enforce this.

## Pricing model

A single recurring price, `STRIPE_PRICE_PRO`. Quantity is always 1. To add
tiers, seats, or metered usage later, extend `create_checkout` and the webhook
role logic — the reference app this came from did exactly that on top of this
shape.

## Routes

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/stripe/checkout` | Create a Checkout Session for the Pro price |
| POST | `/stripe/portal` | Open the Stripe Customer Portal |
| GET | `/stripe/status` | Current subscription state for the user |
| POST | `/stripe/webhook` | Verified Stripe events (no auth; signature-checked) |

All except the webhook require a JWT.

## Checkout flow

1. Frontend `startCheckout()` → `POST /stripe/checkout`.
2. Backend blocks a second subscription if one is active/trialing/past_due.
3. Reuses or creates the Stripe customer, stores `users.stripe_customer_id`.
4. Creates a subscription Checkout Session; success → `/paiement-succes`.
5. The webhook mirrors the subscription locally and sets the role.

## Webhook sync

Verified with `STRIPE_WEBHOOK_SECRET`. Handled events: subscription
created/updated/deleted, `checkout.session.completed`, `invoice.paid`,
`invoice.payment_failed`. Effect: upsert the `subscriptions` row, then set
`role = pro` while active/trialing, else `expired` (never touching `admin`).
Sends a payment-success or cancellation email as appropriate.

> Local testing: `stripe listen --forward-to localhost:8000/stripe/webhook` and
> use the printed signing secret. Test card `4242 4242 4242 4242`.

## Environment

`STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_PRICE_PRO`. The
production webhook endpoint is `https://api.yourdomain.com/stripe/webhook`.
