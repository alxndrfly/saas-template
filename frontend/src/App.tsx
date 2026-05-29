import { lazy, Suspense } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './hooks/useAuth';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';

// Lazy-load everything behind auth / less-common routes.
const DashboardPage = lazy(() => import('./pages/DashboardPage'));
const PaymentSuccessPage = lazy(() => import('./pages/PaymentSuccessPage'));
const ConfirmEmailPage = lazy(() => import('./pages/ConfirmEmailPage'));
const ResetPasswordPage = lazy(() => import('./pages/ResetPasswordPage'));
const SessionRevokedModal = lazy(() => import('./components/SessionRevokedModal'));

function App() {
  const { loading, sessionRevoked } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-brand-600" />
      </div>
    );
  }

  return (
    <Suspense fallback={<div className="min-h-screen bg-slate-50" />}>
      {sessionRevoked && <SessionRevokedModal />}
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/app" element={<DashboardPage />} />
        <Route path="/paiement-succes" element={<PaymentSuccessPage />} />
        <Route path="/confirm-email" element={<ConfirmEmailPage />} />
        <Route path="/reset-password" element={<ResetPasswordPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}

export default App;
