import { useState } from 'react';
import { Button } from '@heroui/react';
import { Lock } from 'lucide-react';
import { startCheckout } from '../lib/stripe';

/**
 * Shown to `free` / `expired` users instead of the tools. Starts Stripe Checkout.
 */
export default function LicenseWall() {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  async function upgrade() {
    setBusy(true);
    setError('');
    try {
      await startCheckout(); // redirects to Stripe
    } catch (e) {
      setError((e as Error).message);
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-md rounded-xl border border-slate-200 bg-white p-8 text-center shadow-sm">
      <Lock className="mx-auto h-10 w-10 text-brand-600" />
      <h2 className="mt-4 text-xl font-bold">Upgrade to Pro</h2>
      <p className="mt-2 text-sm text-slate-600">
        REPLACE_ME — a sentence about what unlocks with a paid plan. Subscribe to access all tools.
      </p>
      {error && <p className="mt-3 text-sm text-red-600">{error}</p>}
      <Button color="primary" radius="sm" className="mt-6 w-full" isLoading={busy} onPress={upgrade}>
        Subscribe
      </Button>
    </div>
  );
}
