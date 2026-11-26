import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { 
  Car, Shield, Cpu, User, LogOut, Menu, X, Bell, 
  MapPin, CheckCircle2, QrCode, Sparkles 
} from 'lucide-react';

interface NavbarProps {
  currentPage: string;
  onNavigate: (page: string) => void;
}

export const Navbar: React.FC<NavbarProps> = ({ currentPage, onNavigate }) => {
  const { user, isAuthenticated, isAdmin, logout } = useAuth();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [userDropdownOpen, setUserDropdownOpen] = useState(false);

  const navItems = [
    { id: 'landing', label: 'Home' },
    { id: 'find-parking', label: 'Find Parking', icon: MapPin },
    { id: 'checkin-checkout', label: 'Check-In / Out', icon: QrCode },
    ...(isAuthenticated ? [{ id: 'dashboard', label: 'My Bookings', icon: Car }] : []),
    ...(isAdmin ? [{ id: 'admin', label: 'Admin Hub', icon: Shield }] : []),
    { id: 'os-lab', label: 'OS Lab', icon: Cpu, badge: 'Concurrency Engine' },
  ];

  return (
    <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          
          {/* Brand Logo */}
          <div 
            onClick={() => onNavigate('landing')}
            className="flex items-center space-x-3 cursor-pointer group"
          >
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-brand-700 via-brand-600 to-emerald-500 flex items-center justify-center text-white shadow-md shadow-brand-500/20 group-hover:scale-105 transition-transform">
              <span className="font-extrabold text-xl tracking-wider">P</span>
            </div>
            <div>
              <div className="flex items-center space-x-1.5">
                <span className="font-bold text-xl text-navy-900 tracking-tight">ParkFlow</span>
                <span className="flex h-2 w-2 relative">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                </span>
              </div>
              <p className="text-[10px] text-slate-500 font-medium tracking-wide uppercase">Smart Mobility Platform</p>
            </div>
          </div>

          {/* Desktop Navigation */}
          <nav className="hidden md:flex items-center space-x-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = currentPage === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => onNavigate(item.id)}
                  className={`flex items-center space-x-1.5 px-3.5 py-2 rounded-lg text-sm font-semibold transition-all ${
                    isActive 
                      ? 'bg-brand-50 text-brand-600 shadow-sm' 
                      : 'text-slate-600 hover:text-navy-900 hover:bg-slate-100/70'
                  }`}
                >
                  {Icon && <Icon className="w-4 h-4" />}
                  <span>{item.label}</span>
                  {item.badge && (
                    <span className="ml-1.5 px-1.5 py-0.5 text-[10px] font-bold rounded-md bg-purple-100 text-purple-700">
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          {/* Right Action Menu */}
          <div className="hidden md:flex items-center space-x-3">
            {isAuthenticated ? (
              <div className="relative">
                <button
                  onClick={() => setUserDropdownOpen(!userDropdownOpen)}
                  className="flex items-center space-x-2.5 px-3 py-1.5 rounded-full border border-slate-200 hover:border-brand-500 bg-white hover:bg-slate-50 transition-all shadow-sm"
                >
                  <div className="w-7 h-7 rounded-full bg-brand-100 text-brand-700 font-bold text-xs flex items-center justify-center">
                    {user?.full_name?.charAt(0) || 'U'}
                  </div>
                  <span className="text-xs font-semibold text-slate-700 max-w-[120px] truncate">
                    {user?.full_name || 'My Account'}
                  </span>
                  {isAdmin && (
                    <span className="px-1.5 py-0.5 text-[9px] font-bold rounded bg-blue-100 text-blue-700 uppercase">
                      Admin
                    </span>
                  )}
                </button>

                {userDropdownOpen && (
                  <div className="absolute right-0 mt-2 w-52 bg-white rounded-xl shadow-xl border border-slate-100 py-1.5 animate-in fade-in slide-in-from-top-2">
                    <div className="px-4 py-2 border-b border-slate-100">
                      <p className="text-xs font-bold text-navy-900 truncate">{user?.full_name}</p>
                      <p className="text-[11px] text-slate-500 truncate">{user?.email}</p>
                    </div>
                    <button
                      onClick={() => { onNavigate('dashboard'); setUserDropdownOpen(false); }}
                      className="w-full text-left px-4 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50 flex items-center space-x-2"
                    >
                      <Car className="w-4 h-4 text-slate-400" />
                      <span>My Bookings & Vehicles</span>
                    </button>
                    {isAdmin && (
                      <button
                        onClick={() => { onNavigate('admin'); setUserDropdownOpen(false); }}
                        className="w-full text-left px-4 py-2 text-xs font-medium text-brand-600 hover:bg-brand-50 flex items-center space-x-2"
                      >
                        <Shield className="w-4 h-4 text-brand-500" />
                        <span>Admin Platform</span>
                      </button>
                    )}
                    <button
                      onClick={() => { logout(); setUserDropdownOpen(false); onNavigate('landing'); }}
                      className="w-full text-left px-4 py-2 text-xs font-medium text-red-600 hover:bg-red-50 flex items-center space-x-2 border-t border-slate-100"
                    >
                      <LogOut className="w-4 h-4 text-red-500" />
                      <span>Sign Out</span>
                    </button>
                  </div>
                )}
              </div>
            ) : (
              <div className="flex items-center space-x-2">
                <button
                  onClick={() => onNavigate('login')}
                  className="px-3.5 py-1.5 rounded-lg text-xs font-bold text-slate-700 hover:text-navy-900 hover:bg-slate-100 transition-colors"
                >
                  Sign In
                </button>
                <button
                  onClick={() => onNavigate('register')}
                  className="px-4 py-1.5 rounded-lg text-xs font-bold bg-brand-600 text-white hover:bg-brand-700 shadow-sm shadow-brand-500/20 transition-all"
                >
                  Get Started
                </button>
              </div>
            )}
          </div>

          {/* Mobile hamburger */}
          <div className="flex md:hidden">
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="p-2 rounded-lg text-slate-600 hover:text-navy-900 hover:bg-slate-100"
            >
              {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>

        </div>
      </div>

      {/* Mobile Menu Dropdown */}
      {mobileMenuOpen && (
        <div className="md:hidden border-b border-slate-200 bg-white px-4 pt-2 pb-4 space-y-1">
          {navItems.map((item) => (
            <button
              key={item.id}
              onClick={() => { onNavigate(item.id); setMobileMenuOpen(false); }}
              className={`w-full text-left px-3 py-2 rounded-lg text-sm font-semibold flex items-center justify-between ${
                currentPage === item.id ? 'bg-brand-50 text-brand-600' : 'text-slate-700'
              }`}
            >
              <span>{item.label}</span>
              {item.badge && <span className="text-[10px] bg-purple-100 text-purple-700 px-1.5 py-0.5 rounded font-bold">{item.badge}</span>}
            </button>
          ))}
          {!isAuthenticated ? (
            <div className="pt-2 border-t border-slate-100 flex space-x-2">
              <button
                onClick={() => { onNavigate('login'); setMobileMenuOpen(false); }}
                className="w-1/2 py-2 text-center text-xs font-bold text-slate-700 border border-slate-200 rounded-lg"
              >
                Sign In
              </button>
              <button
                onClick={() => { onNavigate('register'); setMobileMenuOpen(false); }}
                className="w-1/2 py-2 text-center text-xs font-bold bg-brand-600 text-white rounded-lg shadow-sm"
              >
                Get Started
              </button>
            </div>
          ) : (
            <button
              onClick={() => { logout(); setMobileMenuOpen(false); onNavigate('landing'); }}
              className="w-full text-left px-3 py-2 text-xs font-semibold text-red-600 border-t border-slate-100 mt-2"
            >
              Sign Out
            </button>
          )}
        </div>
      )}
    </header>
  );
};
