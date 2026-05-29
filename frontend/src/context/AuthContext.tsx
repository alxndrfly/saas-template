import { createContext, useCallback, useEffect, useRef, useState, type ReactNode } from 'react';
import {
  type User,
  fetchMe,
  heartbeat as heartbeatApi,
  logout as logoutApi,
} from '../lib/auth';
import { getToken, clearToken } from '../lib/api';

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  sessionRevoked: boolean;
  setUser: (u: User | null) => void;
  refreshUser: () => Promise<void>;
  logout: () => Promise<void>;
}

// eslint-disable-next-line react-refresh/only-export-components
export const AuthContext = createContext<AuthContextValue>({
  user: null,
  loading: true,
  sessionRevoked: false,
  setUser: () => {},
  refreshUser: async () => {},
  logout: async () => {},
});

const HEARTBEAT_MS = 5000;

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [sessionRevoked, setSessionRevoked] = useState(false);
  const heartbeatRef = useRef<number | null>(null);

  const refreshUser = useCallback(async () => {
    if (!getToken()) {
      setUser(null);
      return;
    }
    try {
      setUser(await fetchMe());
    } catch {
      clearToken();
      setUser(null);
    }
  }, []);

  const logout = useCallback(async () => {
    await logoutApi();
    setUser(null);
    setSessionRevoked(false);
  }, []);

  // Boot: load the current user once.
  useEffect(() => {
    (async () => {
      await refreshUser();
      setLoading(false);
    })();
  }, [refreshUser]);

  // Heartbeat: detect a revoked session (single-session enforcement).
  useEffect(() => {
    if (!user) return;
    heartbeatRef.current = window.setInterval(async () => {
      try {
        await heartbeatApi();
      } catch {
        clearToken();
        setUser(null);
        setSessionRevoked(true);
      }
    }, HEARTBEAT_MS);
    return () => {
      if (heartbeatRef.current) window.clearInterval(heartbeatRef.current);
    };
  }, [user]);

  return (
    <AuthContext.Provider
      value={{ user, loading, sessionRevoked, setUser, refreshUser, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}
