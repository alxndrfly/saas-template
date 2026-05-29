import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Button } from '@heroui/react';
import { confirmEmail } from '../lib/auth';

export default function ConfirmEmailPage() {
  const [params] = useSearchParams();
  const [state, setState] = useState<'loading' | 'ok' | 'error'>('loading');

  useEffect(() => {
    const token = params.get('token');
    if (!token) {
      setState('error');
      return;
    }
    confirmEmail(token)
      .then(() => setState('ok'))
      .catch(() => setState('error'));
  }, [params]);

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-50 px-6 text-center">
      {state === 'loading' && <p className="text-slate-600">Confirming your email…</p>}
      {state === 'ok' && (
        <>
          <h1 className="text-2xl font-bold">Email confirmed ✅</h1>
          <Button as={Link} to="/app" color="primary" radius="sm" className="mt-6">
            Open the app
          </Button>
        </>
      )}
      {state === 'error' && (
        <>
          <h1 className="text-2xl font-bold">Invalid or expired link</h1>
          <Button as={Link} to="/app" variant="bordered" radius="sm" className="mt-6">
            Back to the app
          </Button>
        </>
      )}
    </div>
  );
}
