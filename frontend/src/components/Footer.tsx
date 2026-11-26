import React from 'react';
import { Shield, Sparkles, MapPin, Heart } from 'lucide-react';

interface FooterProps {
  onNavigate?: (page: string) => void;
}

export const Footer: React.FC<FooterProps> = ({ onNavigate }) => {
  return (
    <footer className="bg-navy-950 text-slate-400 border-t border-slate-800">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          
          {/* Brand Column */}
          <div className="space-y-3">
            <div className="flex items-center space-x-2.5">
              <div className="w-8 h-8 rounded-lg bg-brand-600 flex items-center justify-center text-white font-extrabold text-base">
                P
              </div>
              <span className="font-bold text-xl text-white tracking-tight">ParkFlow</span>
            </div>
            <p className="text-xs text-slate-400 leading-relaxed">
              Smart parking. Seamless journeys. Enterprise mobility infrastructure powering contactless reservations and facility operations.
            </p>
            <div className="flex items-center space-x-2 text-xs text-emerald-400 pt-1">
              <Shield className="w-4 h-4" />
              <span>OS Concurrency Protected</span>
            </div>
          </div>

          {/* Quick Links */}
          <div>
            <h4 className="text-xs font-bold text-white uppercase tracking-wider mb-3">Mobility Hubs</h4>
            <ul className="space-y-2 text-xs">
              <li><span className="hover:text-white transition-colors cursor-pointer">Bandra Kurla Complex, Mumbai</span></li>
              <li><span className="hover:text-white transition-colors cursor-pointer">Indiranagar 100ft, Bangalore</span></li>
              <li><span className="hover:text-white transition-colors cursor-pointer">Connaught Place, Delhi</span></li>
              <li><span className="hover:text-white transition-colors cursor-pointer">DLF Cyber City, Gurgaon</span></li>
            </ul>
          </div>

          {/* Features */}
          <div>
            <h4 className="text-xs font-bold text-white uppercase tracking-wider mb-3">Platform</h4>
            <ul className="space-y-2 text-xs">
              <li><span className="hover:text-white transition-colors cursor-pointer">Contactless Check-In</span></li>
              <li><span className="hover:text-white transition-colors cursor-pointer">EV Fast-Charging Bays</span></li>
              <li><span className="hover:text-white transition-colors cursor-pointer">Dynamic Pricing Engine</span></li>
              <li><span className="hover:text-white transition-colors cursor-pointer">OS Concurrency Lab</span></li>
            </ul>
          </div>

          {/* Technology */}
          <div>
            <h4 className="text-xs font-bold text-white uppercase tracking-wider mb-3">Concurrency Core</h4>
            <p className="text-xs text-slate-400 leading-relaxed mb-2">
              Backed by real Operating Systems resource management: Mutex locks, semaphores, condition variables, and Banker's Algorithm.
            </p>
            <div className="inline-block px-2.5 py-1 rounded bg-slate-900 border border-slate-800 text-[11px] text-slate-300 font-mono">
              v2.0 Enterprise SaaS
            </div>
          </div>

        </div>

        <div className="border-t border-slate-900 pt-6 flex flex-col md:flex-row items-center justify-between text-xs text-slate-500">
          <p>© 2026 ParkFlow Technologies Inc. All rights reserved.</p>
          <div className="flex items-center space-x-4 mt-2 md:mt-0">
            <span>Privacy Policy</span>
            <span>Terms of Service</span>
            <span>Security Status</span>
          </div>
        </div>
      </div>
    </footer>
  );
};
