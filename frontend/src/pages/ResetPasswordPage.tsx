import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Button, Input } from '@heroui/react';
import { resetPassword } from '../lib/auth';

export default function ResetPasswordPage() {
  const [params] = useSearchParams();
  const token = params.get('token') || '';
  const [password, setPassword] = useState('');
  const [done, setDone] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function submit() {
    setBusy(true);
    setError('');
    try {
      await resetPassword(token, password);
      setDone(true);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 px-6">
      <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-8 shadow-sm">
        <h1 className="text-xl font-bold">Reset your password</h1>
        {done ? (
          <>
            <p className="mt-4 text-sm text-green-600">Password updated. You can sign in now.</p>
            <Button as={Link} to="/login" color="primary" radius="sm" className="mt-6 w-full">
              Sign in
            </Button>
          </>
        ) : (
          <>
            <Input
              type="password"
              label="New password"
              value={password}
              onValueChange={setPassword}
              radius="sm"
              className="mt-4"
            />
            {error && <p className="mt-3 text-sm text-red-600">{error}</p>}
            <Button
              color="primary"
              radius="sm"
              className="mt-6 w-full"
              isLoading={busy}
              isDisabled={!token || password.length < 6}
              onPress={submit}
            >
              Update password
            </Button>
          </>
        )}
      </div>
    </div>
  );
}
