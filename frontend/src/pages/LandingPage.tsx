import { Link } from 'react-router-dom';
import { Button } from '@heroui/react';
import { Zap, Shield, Sparkles, Check } from 'lucide-react';

// ---------------------------------------------------------------------------
// Generic SaaS landing page with PLACEHOLDER copy.
// Replace PRODUCT_NAME and every "REPLACE_ME" string with your product's
// messaging. Keep the section structure — it's a solid default for any SaaS.
// ---------------------------------------------------------------------------
const PRODUCT_NAME = 'SaaS Template';

const FEATURES = [
  { icon: Zap, title: 'REPLACE_ME — Fast', body: 'A short sentence about the first core benefit of your product.' },
  { icon: Shield, title: 'REPLACE_ME — Secure', body: 'A short sentence about trust, privacy, or reliability.' },
  { icon: Sparkles, title: 'REPLACE_ME — Smart', body: 'A short sentence about the AI / automation value you provide.' },
];

const PRICING_FEATURES = [
  'REPLACE_ME — key capability one',
  'REPLACE_ME — key capability two',
  'REPLACE_ME — key capability three',
  'Priority support',
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white text-slate-900">
      {/* Nav */}
      <header className="sticky top-0 z-30 border-b border-slate-100 bg-white/90 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <span className="text-lg font-bold">{PRODUCT_NAME}</span>
          <nav className="flex items-center gap-3">
            <a href="#features" className="hidden text-sm text-slate-600 hover:text-slate-900 sm:block">Features</a>
            <a href="#pricing" className="hidden text-sm text-slate-600 hover:text-slate-900 sm:block">Pricing</a>
            <Button as={Link} to="/login" color="primary" size="sm" radius="sm">
              Sign in
            </Button>
          </nav>
        </div>
      </header>

      {/* Hero */}
      <section className="mx-auto max-w-6xl px-6 py-24 text-center">
        <h1 className="mx-auto max-w-3xl text-4xl font-extrabold tracking-tight sm:text-5xl">
          REPLACE_ME — A bold one-line promise about what your product does.
        </h1>
        <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-600">
          REPLACE_ME — One or two sentences expanding on the promise: who it's for and the
          outcome they get.
        </p>
        <div className="mt-8 flex justify-center gap-3">
          <Button as={Link} to="/login" color="primary" size="lg" radius="sm">
            Get started
          </Button>
          <Button as="a" href="#features" variant="bordered" size="lg" radius="sm">
            Learn more
          </Button>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="border-t border-slate-100 bg-slate-50 py-20">
        <div className="mx-auto max-w-6xl px-6">
          <h2 className="text-center text-3xl font-bold">Everything you need</h2>
          <div className="mt-12 grid gap-6 sm:grid-cols-3">
            {FEATURES.map(({ icon: Icon, title, body }) => (
              <div key={title} className="rounded-lg border border-slate-200 bg-white p-6">
                <Icon className="h-8 w-8 text-brand-600" />
                <h3 className="mt-4 text-lg font-semibold">{title}</h3>
                <p className="mt-2 text-sm text-slate-600">{body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" className="py-20">
        <div className="mx-auto max-w-md px-6">
          <h2 className="text-center text-3xl font-bold">Simple pricing</h2>
          <div className="mt-10 rounded-2xl border border-slate-200 p-8 shadow-sm">
            <div className="text-sm font-medium uppercase tracking-wide text-brand-600">Pro</div>
            <div className="mt-2 flex items-baseline gap-1">
              <span className="text-4xl font-extrabold">$XX</span>
              <span className="text-slate-500">/month</span>
            </div>
            <ul className="mt-6 space-y-3">
              {PRICING_FEATURES.map((f) => (
                <li key={f} className="flex items-center gap-2 text-sm text-slate-700">
                  <Check className="h-4 w-4 text-brand-600" /> {f}
                </li>
              ))}
            </ul>
            <Button as={Link} to="/login" color="primary" radius="sm" className="mt-8 w-full">
              Start now
            </Button>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="border-t border-slate-100 bg-brand-600 py-16 text-center text-white">
        <h2 className="text-3xl font-bold">REPLACE_ME — Final call to action</h2>
        <p className="mt-3 text-brand-100">Join today and see the difference.</p>
        <Button as={Link} to="/login" size="lg" radius="sm" className="mt-6 bg-white text-brand-700">
          Get started
        </Button>
      </section>

      <footer className="border-t border-slate-100 py-8 text-center text-sm text-slate-500">
        © {new Date().getFullYear()} {PRODUCT_NAME}. All rights reserved.
      </footer>
    </div>
  );
}
