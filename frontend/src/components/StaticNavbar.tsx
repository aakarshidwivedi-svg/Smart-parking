import React, { useState } from 'react';
import { Cpu, Home, MapPin, Menu, X } from 'lucide-react';

export type Page = 'landing' | 'find-parking' | 'os-lab';

interface StaticNavbarProps {
  currentPage: Page;
  onNavigate: (page: Page) => void;
}

const items: { id: Page; label: string; icon: typeof Home }[] = [
  { id: 'landing', label: 'Home', icon: Home },
  { id: 'find-parking', label: 'Explore Hubs', icon: MapPin },
  { id: 'os-lab', label: 'OS Lab', icon: Cpu },
];

export const StaticNavbar: React.FC<StaticNavbarProps> = ({ currentPage, onNavigate }) => {
  const [menuOpen, setMenuOpen] = useState(false);

  const navigate = (page: Page) => {
    onNavigate(page);
    setMenuOpen(false);
  };

  return (
    <header className="sticky top-0 z-50 border-b border-slate-200 bg-white/95 backdrop-blur-md">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <button onClick={() => navigate('landing')} className="flex items-center gap-3 text-left">
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-tr from-brand-700 via-brand-600 to-emerald-500 text-xl font-extrabold text-white shadow-md">
            P
          </span>
          <span>
            <span className="block text-xl font-bold tracking-tight text-navy-900">ParkFlow</span>
            <span className="block text-[10px] font-medium uppercase tracking-wide text-slate-500">Smart Mobility Showcase</span>
          </span>
        </button>

        <nav className="hidden items-center gap-1 md:flex" aria-label="Main navigation">
          {items.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              onClick={() => navigate(id)}
              aria-current={currentPage === id ? 'page' : undefined}
              className={`flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-sm font-semibold transition-colors ${
                currentPage === id
                  ? 'bg-brand-50 text-brand-600'
                  : 'text-slate-600 hover:bg-slate-100 hover:text-navy-900'
              }`}
            >
              <Icon className="h-4 w-4" />
              {label}
            </button>
          ))}
        </nav>

        <button
          className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 md:hidden"
          onClick={() => setMenuOpen((open) => !open)}
          aria-label={menuOpen ? 'Close menu' : 'Open menu'}
          aria-expanded={menuOpen}
        >
          {menuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </button>
      </div>

      {menuOpen && (
        <nav className="space-y-1 border-t border-slate-200 bg-white px-4 py-3 md:hidden" aria-label="Mobile navigation">
          {items.map(({ id, label }) => (
            <button
              key={id}
              onClick={() => navigate(id)}
              aria-current={currentPage === id ? 'page' : undefined}
              className={`block w-full rounded-lg px-3 py-2 text-left text-sm font-semibold ${
                currentPage === id ? 'bg-brand-50 text-brand-600' : 'text-slate-700'
              }`}
            >
              {label}
            </button>
          ))}
        </nav>
      )}
    </header>
  );
};
