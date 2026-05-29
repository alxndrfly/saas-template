import { apiFetch } from './api';

export interface SubscriptionStatus {
  active: boolean;
  role: string;
  status?: string;
  current_period_end?: string | null;
  cancel_at_period_end?: boolean;
}

/** Start Stripe Checkout for the Pro plan, then redirect the browser to Stripe. */
export async function startCheckout(): Promise<void> {
  const { url } = await apiFetch<{ url: string }>('/stripe/checkout', { method: 'POST' });
  window.location.href = url;
}

/** Open the Stripe Customer Portal. */
export async function openPortal(): Promise<void> {
  const { url } = await apiFetch<{ url: string }>('/stripe/portal', { method: 'POST' });
  window.location.href = url;
}

export const getSubscriptionStatus = () =>
  apiFetch<SubscriptionStatus>('/stripe/status');
