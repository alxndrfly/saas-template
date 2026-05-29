import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button, Textarea } from '@heroui/react';
import { useAuth } from '../hooks/useAuth';
import { apiFetch } from '../lib/api';
import { streamJob } from '../lib/sse';
import MainLayout from '../components/MainLayout';
import LicenseWall from '../components/LicenseWall';

const BLOCKED_ROLES = ['free', 'expired'];

export default function DashboardPage() {
  const { user, sessionRevoked } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    if (!user && !sessionRevoked) navigate('/login', { replace: true });
  }, [user, sessionRevoked, navigate]);

  if (!user) return null;

  return (
    <MainLayout>
      {BLOCKED_ROLES.includes(user.role) ? <LicenseWall /> : <GenerateTool />}
    </MainLayout>
  );
}

/**
 * Example feature: text generation over the job → SSE pipeline.
 * This is the reference implementation to copy for real features.
 */
function GenerateTool() {
  const [prompt, setPrompt] = useState('');
  const [output, setOutput] = useState('');
  const [status, setStatus] = useState<'idle' | 'running' | 'done' | 'error'>('idle');
  const [error, setError] = useState('');

  async function run() {
    setOutput('');
    setError('');
    setStatus('running');
    try {
      const { job_id } = await apiFetch<{ job_id: string }>('/jobs/new', { method: 'POST' });
      await apiFetch('/generate/commit', {
        method: 'POST',
        body: JSON.stringify({ job_id, prompt }),
      });
      streamJob('generate', job_id, {
        onProgress: (d) => setOutput((prev) => prev + (d.delta ?? '')),
        onResult: (d) => d.text && setOutput(d.text),
        onError: (d) => {
          setError(d.msg || 'Generation failed');
          setStatus('error');
        },
        onDone: () => setStatus((s) => (s === 'error' ? s : 'done')),
      });
    } catch (e) {
      setError((e as Error).message);
      setStatus('error');
    }
  }

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-700 dark:bg-slate-800">
      <h1 className="text-xl font-bold text-slate-900 dark:text-white">Generate</h1>
      <p className="mt-1 text-sm text-slate-500">
        Example feature wired to the streaming job pipeline. Replace with your own tool.
      </p>

      <Textarea
        className="mt-4"
        minRows={3}
        label="Prompt"
        value={prompt}
        onValueChange={setPrompt}
        radius="sm"
      />

      <Button
        color="primary"
        radius="sm"
        className="mt-4"
        isLoading={status === 'running'}
        isDisabled={!prompt.trim()}
        onPress={run}
      >
        Generate
      </Button>

      {error && <p className="mt-4 text-sm text-red-600">{error}</p>}

      {output && (
        <div className="mt-4 whitespace-pre-wrap rounded-md border border-slate-200 bg-slate-50 p-4 text-sm text-slate-800 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100">
          {output}
        </div>
      )}
    </div>
  );
}
