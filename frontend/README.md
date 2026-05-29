# Frontend — React + TypeScript + Vite + Tailwind + HeroUI

```
src/
├── main.tsx              # providers: Router → HeroUI → Theme → Auth → App
├── App.tsx               # routes (public + lazy-loaded protected pages)
├── index.css             # Tailwind entry
├── pages/
│   ├── LandingPage.tsx        # public marketing page (PLACEHOLDER copy)
│   ├── LoginPage.tsx          # hosts LoginForm
│   ├── DashboardPage.tsx      # protected app shell + example "Generate" tool
│   ├── PaymentSuccessPage.tsx # Stripe redirect target
│   ├── ConfirmEmailPage.tsx
│   └── ResetPasswordPage.tsx
├── components/
│   ├── MainLayout.tsx         # header + sidebar chrome
│   ├── LoginForm.tsx          # login / register / forgot in one
│   ├── LicenseWall.tsx        # blocks free/expired, starts checkout
│   └── SessionRevokedModal.tsx
├── context/AuthContext.tsx    # JWT lifecycle + 5s heartbeat + revoked detection
├── contexts/ThemeContext.tsx  # light/dark toggle
├── hooks/                     # useAuth, useTheme
└── lib/
    ├── api.ts            # API_URL + token storage + apiFetch helper
    ├── auth.ts           # register/login/logout/me/heartbeat/reset
    ├── stripe.ts         # checkout/portal/status
    └── sse.ts            # streamJob() — shared SSE client for job features
```

## Conventions

- **API base URL** comes from `VITE_API_URL` (see `.env.example`).
- **JWT** lives in `localStorage` under `auth_token`; `apiFetch` attaches it.
- **Feature pages** use the job pipeline: `POST /jobs/new` → `POST /<feature>/commit`
  → `streamJob('<feature>', ...)`. `DashboardPage`'s `GenerateTool` is the reference.
- **Styling**: Tailwind utility classes + HeroUI components. Recolor via the
  `brand` palette in `tailwind.config.js` and the HeroUI `primary` theme color.

## Build / lint / typecheck (reference — see START_HERE.md)

```bash
npm install
npm run dev       # local dev server
npm run build     # production build into dist/
npm run lint
```

See `../FRONTEND.md` for the full reference.
