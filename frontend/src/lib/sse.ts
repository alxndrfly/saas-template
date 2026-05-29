import { API_URL, getToken } from './api';

/**
 * Shared SSE helper for job-based features.
 * EventSource cannot set headers, so the JWT is passed as a query param.
 *
 * Usage:
 *   const { job_id } = await apiFetch('/jobs/new', { method: 'POST' });
 *   await apiFetch('/generate/commit', { method:'POST', body: JSON.stringify({ job_id, prompt }) });
 *   const es = streamJob('generate', job_id, { onProgress, onResult, onDone });
 */
export interface SSECallbacks {
  onStarted?: (data: any) => void;
  onQueued?: (data: any) => void;
  onProgress?: (data: any) => void;
  onResult?: (data: any) => void;
  onError?: (data: any) => void;
  onDone?: (data: any) => void;
}

export function streamJob(feature: string, jobId: string, cb: SSECallbacks): EventSource {
  const token = getToken() || '';
  const url = `${API_URL}/${feature}/stream?job_id=${jobId}&token=${encodeURIComponent(token)}`;
  const es = new EventSource(url);

  const on = (name: string, fn?: (d: any) => void) =>
    es.addEventListener(name, (e) => fn?.(JSON.parse((e as MessageEvent).data)));

  on('started', cb.onStarted);
  on('queued', cb.onQueued);
  on('progress', cb.onProgress);
  on('result', cb.onResult);
  on('error', cb.onError);
  es.addEventListener('done', (e) => {
    cb.onDone?.(JSON.parse((e as MessageEvent).data));
    es.close();
  });

  return es;
}
