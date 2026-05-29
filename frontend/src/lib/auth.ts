import { API_URL, apiFetch, setToken, clearToken, authHeaders } from './api';

export interface User {
  id: string;
  email: string;
  role: string;
  first_name?: string | null;
  last_name?: string | null;
  email_confirmed?: boolean;
  trial_ends_at?: string | null;
}

export interface AuthResponse {
  token: string;
  user: User;
}

export interface RegisterData {
  email: string;
  password: string;
  first_name?: string;
  last_name?: string;
}

export async function register(data: RegisterData): Promise<AuthResponse> {
  const res = await apiFetch<AuthResponse>('/auth/register', {
    method: 'POST',
    body: JSON.stringify(data),
  });
  setToken(res.token);
  return res;
}

/** Returns either an auth response, or { conflict } when another session is active. */
export async function login(
  email: string,
  password: string,
  force = false,
): Promise<AuthResponse & { conflict?: boolean; last_seen?: string }> {
  const res = await fetch(`${API_URL}/auth/login?force=${force}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ identifier: email, password }),
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: 'Login failed' }));
    throw new Error(body.detail || 'Login failed');
  }
  const data = await res.json();
  if (data.token) setToken(data.token);
  return data;
}

export async function fetchMe(): Promise<User> {
  const { user } = await apiFetch<{ user: User }>('/auth/me');
  return user;
}

export async function heartbeat(): Promise<void> {
  const res = await fetch(`${API_URL}/auth/heartbeat`, { headers: authHeaders() });
  if (!res.ok) throw new Error('SESSION_REVOKED');
}

export async function logout(): Promise<void> {
  try {
    await apiFetch('/auth/logout', { method: 'POST' });
  } finally {
    clearToken();
  }
}

export const forgotPassword = (email: string) =>
  apiFetch('/auth/forgot-password', { method: 'POST', body: JSON.stringify({ email }) });

export const resetPassword = (token: string, password: string) =>
  apiFetch('/auth/reset-password', { method: 'POST', body: JSON.stringify({ token, password }) });

export const confirmEmail = (token: string) =>
  apiFetch(`/auth/confirm-email?token=${encodeURIComponent(token)}`, { method: 'POST' });
