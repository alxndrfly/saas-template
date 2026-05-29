import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { CheckCircle } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';

export default function PaymentSuccessPage() {
  const { refreshUser } = useAuth();
  const navigate = useNavigate();

  // Stripe redirects here after checkout. Refresh the user (role may now be `pro`)
  // and bounce back into the app.
  useEffect(() => {
    (async () => {
      await refreshUser();
      const t = setTimeout(() => navigate('/app', { replace: true }), 2500);
      return () => clearTimeout(t);
    })();
  }, [refreshUser, navigate]);

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-50 px-6 text-center">
      <CheckCircle className="h-14 w-14 text-green-600" />
      <h1 className="mt-4 text-2xl font-bold">Payment successful</h1>
      <p className="mt-2 text-slate-600">Your subscription is active. Redirecting…</p>
    </div>
  );
}
