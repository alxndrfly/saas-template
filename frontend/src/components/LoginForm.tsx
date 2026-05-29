import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button, Input } from '@heroui/react';
import { useAuth } from '../hooks/useAuth';
import { login, register, forgotPassword } from '../lib/auth';

type Mode = 'login' | 'register' | 'forgot';

export default function LoginForm() {
  const navigate = useNavigate();
  const { setUser } = useAuth();

  const [mode, setMode] = useState<Mode>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [error, setError] = useState('');
  const [info, setInfo] = useState('');
  const [busy, setBusy] = useState(false);
  const [conflict, setConflict] = useState(false);

  async function submit(force = false) {
    setError('');
    setInfo('');
    setBusy(true);
    try {
      if (mode === 'login') {
        const res = await login(email, password, force);
        if (res.conflict) {
          setConflict(true);
          return;
        }
        setUser(res.user);
        navigate('/app');
      } else if (mode === 'register') {
        const res = await register({ email, password, first_name: firstName, last_name: lastName });
        setUser(res.user);
        navigate('/app');
      } else {
        await forgotPassword(email);
        setInfo('If an account exists, a reset link has been sent.');
      }
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-xl font-bold">
        {mode === 'login' ? 'Sign in' : mode === 'register' ? 'Create account' : 'Reset password'}
      </h1>

      {mode === 'register' && (
        <div className="flex gap-2">
          <Input label="First name" value={firstName} onValueChange={setFirstName} radius="sm" />
          <Input label="Last name" value={lastName} onValueChange={setLastName} radius="sm" />
        </div>
      )}

      <Input type="email" label="Email" value={email} onValueChange={setEmail} radius="sm" />

      {mode !== 'forgot' && (
        <Input type="password" label="Password" value={password} onValueChange={setPassword} radius="sm" />
      )}

      {error && <p className="text-sm text-red-600">{error}</p>}
      {info && <p className="text-sm text-green-600">{info}</p>}

      {conflict ? (
        <div className="rounded-md border border-amber-200 bg-amber-50 p-3 text-sm">
          <p className="text-amber-800">This account is already signed in elsewhere.</p>
          <Button color="primary" radius="sm" className="mt-2 w-full" isLoading={busy} onPress={() => submit(true)}>
            Sign in here and sign out the other session
          </Button>
        </div>
      ) : (
        <Button color="primary" radius="sm" isLoading={busy} onPress={() => submit(false)}>
          {mode === 'login' ? 'Sign in' : mode === 'register' ? 'Create account' : 'Send reset link'}
        </Button>
      )}

      <div className="flex justify-between text-sm text-slate-500">
        {mode === 'login' ? (
          <>
            <button onClick={() => setMode('register')}>Create account</button>
            <button onClick={() => setMode('forgot')}>Forgot password?</button>
          </>
        ) : (
          <button onClick={() => setMode('login')}>Back to sign in</button>
        )}
      </div>
    </div>
  );
}
