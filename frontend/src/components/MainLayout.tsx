import { type ReactNode } from 'react';
import { Button } from '@heroui/react';
import { Moon, Sun, LogOut } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { useTheme } from '../hooks/useTheme';

/**
 * App chrome: top bar + a simple sidebar. Feature pages render as `children`.
 * Add nav items to the sidebar as you build out features.
 */
export default function MainLayout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const displayName =
    user?.last_name || user?.first_name
      ? `${user?.first_name ?? ''} ${user?.last_name ?? ''}`.trim()
      : user?.email;

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-900">
      <header className="flex items-center justify-between border-b border-slate-200 bg-white px-6 py-3 dark:border-slate-700 dark:bg-slate-800">
        <span className="font-bold text-slate-900 dark:text-white">SaaS Template</span>
        <div className="flex items-center gap-2">
          <span className="hidden text-sm text-slate-500 sm:block">{displayName}</span>
          <span className="rounded-full bg-brand-100 px-2 py-0.5 text-xs font-medium text-brand-700">
            {user?.role}
          </span>
          <Button isIconOnly size="sm" variant="light" radius="sm" onPress={toggleTheme} aria-label="Toggle theme">
            {theme === 'light' ? <Moon className="h-4 w-4" /> : <Sun className="h-4 w-4" />}
          </Button>
          <Button isIconOnly size="sm" variant="light" radius="sm" onPress={logout} aria-label="Sign out">
            <LogOut className="h-4 w-4" />
          </Button>
        </div>
      </header>

      <div className="mx-auto flex max-w-6xl gap-6 px-6 py-6">
        <aside className="hidden w-48 shrink-0 sm:block">
          <nav className="flex flex-col gap-1 text-sm">
            {/* Add one entry per feature page. */}
            <a className="rounded-md bg-brand-50 px-3 py-2 font-medium text-brand-700" href="#">
              Generate
            </a>
          </nav>
        </aside>

        <main className="min-w-0 flex-1">{children}</main>
      </div>
    </div>
  );
}
