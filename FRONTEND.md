# Frontend — React + TypeScript + Vite

SPA in `frontend/`. Tailwind for styling, HeroUI for components, React Router v6.

## Stack

| Area | Tech |
| --- | --- |
| Framework | React 18 + TypeScript + Vite |
| Styling | Tailwind CSS |
| Components | HeroUI (`@heroui/react`) |
| Icons | Lucide React |
| Routing | React Router v6 |
| Networking | native `fetch` + `EventSource` |

## Provider stack (`main.tsx`)

```text
BrowserRouter
  HeroUIProvider
    ThemeProvider
      AuthProvider
        App
```

## Routes (`App.tsx`)

| Path | Component | Access |
| --- | --- | --- |
| `/` | `LandingPage` | Public |
| `/login` | `LoginPage` | Public (redirects to `/app` if signed in) |
| `/app` | `DashboardPage` | Protected |
| `/paiement-succes` | `PaymentSuccessPage` | Stripe return |
| `/confirm-email` | `ConfirmEmailPage` | Public |
| `/reset-password` | `ResetPasswordPage` | Public |
| `*` | redirect to `/` | Fallback |

Landing and login ship in the entry bundle; everything else is lazy-loaded.
`SessionRevokedModal` mounts only when `sessionRevoked` is true. `vite.config.ts`
splits vendor chunks (react, HeroUI, framer-motion).

## Auth UX (`context/AuthContext.tsx`)

- JWT stored in `localStorage` under `auth_token` (see `lib/api.ts`).
- Boot calls `GET /auth/me`; `loading` gates the first render.
- A 5-second heartbeat (`GET /auth/heartbeat`) detects revoked sessions →
  clears auth and flips `sessionRevoked`.
- `LoginForm` is one screen with three modes: login, register, forgot. Login
  handles the single-session conflict (offers a "sign in here" force action).

## `lib/` modules

| File | Role |
| --- | --- |
| `api.ts` | `API_URL`, token storage, `apiFetch()` (JSON + auth + error unwrap) |
| `auth.ts` | register/login/logout/me/heartbeat/forgot/reset/confirm |
| `stripe.ts` | `startCheckout()`, `openPortal()`, `getSubscriptionStatus()` |
| `sse.ts` | `streamJob(feature, jobId, callbacks)` — shared SSE client |

## App shell (`components/MainLayout.tsx`)

Header (brand, role badge, theme toggle, logout) + a simple sidebar + content.
`DashboardPage` shows `LicenseWall` for `free`/`expired` users, otherwise the
feature tools. Add one sidebar entry per feature.

## Feature pattern

`DashboardPage`'s `GenerateTool` is the reference. To add a feature:

```ts
const { job_id } = await apiFetch('/jobs/new', { method: 'POST' });
await apiFetch('/myfeature/commit', { method: 'POST', body: JSON.stringify({ job_id, ...input }) });
streamJob('myfeature', job_id, {
  onProgress: (d) => /* append d.delta */,
  onResult:   (d) => /* final payload */,
  onError:    (d) => /* show d.msg */,
  onDone:     ()  => /* finish */,
});
```

## Billing UX

`LicenseWall.tsx` blocks `free`/`expired` and calls `startCheckout()` (redirects
to Stripe). `PaymentSuccessPage` refreshes the user (role becomes `pro`) and
returns to `/app`. Extend with a profile/subscription panel using
`getSubscriptionStatus()` + `openPortal()` as the product grows.

## Theming

`ThemeContext` toggles a `dark` class on `<html>` and persists to `localStorage`.
Recolor the whole app via the `brand` palette in `tailwind.config.js` and the
HeroUI `primary` color in the same file. Public/auth pages are designed light;
the app shell supports light + dark.

## Environment

`VITE_API_URL` (see `frontend/.env.example`) — baked in at build time, so set it
before `npm run build` / the Docker build.

## Verify

```bash
cd frontend && npm run build && npm run lint
```
