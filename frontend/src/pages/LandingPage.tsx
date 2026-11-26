import React, { useState } from 'react';
import { 
  Search, MapPin, Calendar, Clock, Shield, Zap, Car, 
  ArrowRight, CheckCircle2, Star, Sparkles, Navigation, 
  QrCode, CreditCard, ChevronRight, HelpCircle 
} from 'lucide-react';
import { Facility } from '../types';

interface LandingPageProps {
  onNavigate?: (page: string, params?: any) => void;
  facilities?: Facility[];
  onExplore?: () => void;
  onSelectFacility?: (id: number) => void;
  onOpenOsLab?: () => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({ 
  onNavigate, 
  facilities: initialFacilities = [],
  onExplore,
  onSelectFacility,
  onOpenOsLab
}) => {
  const [city, setCity] = useState('Mumbai');
  const [date, setDate] = useState('Today');
  const [time, setTime] = useState('Now');
  const [facilities, setFacilities] = useState<Facility[]>(initialFacilities);

  React.useEffect(() => {
    if (initialFacilities.length === 0) {
      import('../api/client').then(({ api }) => {
        api.getFacilities().then(setFacilities).catch(() => {});
      });
    } else {
      setFacilities(initialFacilities);
    }
  }, [initialFacilities]);

  const handleNavigate = (page: string, params?: any) => {
    if (page === 'find-parking' && onExplore) {
      onExplore();
    } else if (page === 'facility-detail' && onSelectFacility && params?.facilityId) {
      onSelectFacility(params.facilityId);
    } else if (page === 'os-lab' && onOpenOsLab) {
      onOpenOsLab();
    } else if (onNavigate) {
      onNavigate(page, params);
    }
  };

  const totalBays = facilities.reduce((sum, f) => sum + f.total_slots, 0);
  const totalAvailable = facilities.reduce((sum, f) => sum + f.available_slots, 0);

  return (
    <div className="space-y-16 pb-16">
      
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-b from-brand-50/50 via-white to-slate-50 border-b border-slate-200/80 pt-16 pb-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          
          <div className="text-center max-w-3xl mx-auto space-y-4">
            <div className="inline-flex items-center space-x-2 px-3 py-1.5 rounded-full bg-brand-100/70 text-brand-700 text-xs font-bold tracking-wide">
              <Sparkles className="w-3.5 h-3.5 text-brand-600" />
              <span>Next-Gen Smart Mobility & Parking Infrastructure</span>
            </div>

            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold text-navy-900 tracking-tight leading-[1.15]">
              Smart parking. <br />
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-brand-600 to-teal-500">
                Seamless journeys.
              </span>
            </h1>

            <p className="text-base sm:text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed">
              Reserve guaranteed parking bays in advance with contactless gate entry, EV supercharging, and automated checkout across India's top mobility hubs.
            </p>
          </div>

          {/* Quick Search Widget Card */}
          <div className="mt-10 max-w-4xl mx-auto bg-white rounded-2xl shadow-xl shadow-slate-200/60 border border-slate-200/90 p-4 sm:p-5">
            <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 items-center">
              
              {/* City selector */}
              <div className="space-y-1">
                <label className="text-[11px] font-bold text-slate-500 uppercase tracking-wider flex items-center space-x-1">
                  <MapPin className="w-3.5 h-3.5 text-brand-600" />
                  <span>City Hub</span>
                </label>
                <select 
                  value={city}
                  onChange={(e) => setCity(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-sm font-semibold text-navy-900 focus:outline-none focus:ring-2 focus:ring-brand-500"
                >
                  <option value="Mumbai">Mumbai (BKC)</option>
                  <option value="Bangalore">Bangalore (Indiranagar)</option>
                  <option value="Delhi">Delhi (Connaught Place)</option>
                  <option value="Gurgaon">Gurgaon (Cyber City)</option>
                </select>
              </div>

              {/* Date */}
              <div className="space-y-1">
                <label className="text-[11px] font-bold text-slate-500 uppercase tracking-wider flex items-center space-x-1">
                  <Calendar className="w-3.5 h-3.5 text-brand-600" />
                  <span>Arrival Date</span>
                </label>
                <select
                  value={date}
                  onChange={(e) => setDate(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-sm font-semibold text-navy-900 focus:outline-none focus:ring-2 focus:ring-brand-500"
                >
                  <option value="Today">Today</option>
                  <option value="Tomorrow">Tomorrow</option>
                  <option value="Weekend">This Weekend</option>
                </select>
              </div>

              {/* Time */}
              <div className="space-y-1">
                <label className="text-[11px] font-bold text-slate-500 uppercase tracking-wider flex items-center space-x-1">
                  <Clock className="w-3.5 h-3.5 text-brand-600" />
                  <span>Time</span>
                </label>
                <select
                  value={time}
                  onChange={(e) => setTime(e.target.value)}
                  className="w-full bg-slate-50 border border-slate-200 rounded-xl px-3 py-2 text-sm font-semibold text-navy-900 focus:outline-none focus:ring-2 focus:ring-brand-500"
                >
                  <option value="Now">Now (Immediate Entry)</option>
                  <option value="In 1 Hour">In 1 Hour</option>
                  <option value="Evening (06:00 PM)">Evening (06:00 PM)</option>
                </select>
              </div>

              {/* CTA Search Button */}
              <div className="pt-2 sm:pt-4">
                <button
                  onClick={() => handleNavigate('find-parking', { city })}
                  className="w-full py-2.5 px-4 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-bold text-sm shadow-md shadow-brand-500/25 transition-all flex items-center justify-center space-x-2"
                >
                  <Search className="w-4 h-4" />
                  <span>Search Spaces</span>
                </button>
              </div>

            </div>

            {/* Real-time Ticker */}
            <div className="mt-4 pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between text-xs text-slate-500">
              <div className="flex items-center space-x-2 font-medium">
                <span className="flex h-2 w-2 relative">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                </span>
                <span>{totalAvailable} of {totalBays} slots available right now</span>
              </div>
              <div className="flex items-center space-x-4 text-[11px]">
                <span className="flex items-center space-x-1"><Shield className="w-3.5 h-3.5 text-emerald-600" /> <span>Zero Double Booking Guarantee</span></span>
                <span className="flex items-center space-x-1"><Zap className="w-3.5 h-3.5 text-cyan-600" /> <span>EV Supercharging</span></span>
              </div>
            </div>

          </div>

        </div>
      </section>

      {/* How It Works (3 Steps) */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-2xl mx-auto mb-10">
          <span className="text-xs font-bold uppercase tracking-wider text-brand-600">Frictionless Mobility</span>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-navy-900 mt-1">How ParkFlow Works</h2>
          <p className="text-sm text-slate-600 mt-2">Zero circling for spaces. Zero paper tickets. Pure automated precision.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          
          <div className="bg-white rounded-2xl p-6 border border-slate-200/90 shadow-sm hover:shadow-md transition-shadow">
            <div className="w-12 h-12 rounded-xl bg-brand-50 text-brand-600 flex items-center justify-center font-extrabold text-lg mb-4">
              1
            </div>
            <h3 className="font-bold text-base text-navy-900 mb-2">Search & Select Bay</h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              Find verified parking facilities near your destination. View live visual bay layouts (Regular, EV, Accessible, VIP) and lock your bay with atomic mutex protection.
            </p>
          </div>

          <div className="bg-white rounded-2xl p-6 border border-slate-200/90 shadow-sm hover:shadow-md transition-shadow">
            <div className="w-12 h-12 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center font-extrabold text-lg mb-4">
              2
            </div>
            <h3 className="font-bold text-base text-navy-900 mb-2">Contactless Gate Entry</h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              Arrive at the barrier. Automated number plate recognition or your digital QR pass opens the gate. Drive directly into your assigned bay monitored by IoT sensors.
            </p>
          </div>

          <div className="bg-white rounded-2xl p-6 border border-slate-200/90 shadow-sm hover:shadow-md transition-shadow">
            <div className="w-12 h-12 rounded-xl bg-purple-50 text-purple-600 flex items-center justify-center font-extrabold text-lg mb-4">
              3
            </div>
            <h3 className="font-bold text-base text-navy-900 mb-2">Automated Exit & Pay</h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              When ready, drive through the exit gate. The duration is tracked to the minute and charged seamlessly via UPI or Card. Instant digital invoice delivered.
            </p>
          </div>

        </div>
      </section>

      {/* Featured Facilities Preview */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-brand-600">Prime Locations</span>
            <h2 className="text-2xl sm:text-3xl font-extrabold text-navy-900 mt-1">Featured Mobility Hubs</h2>
          </div>
          <button 
            onClick={() => handleNavigate('find-parking')}
            className="text-xs font-bold text-brand-600 hover:text-brand-700 flex items-center space-x-1"
          >
            <span>View All Facilities</span>
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {facilities.slice(0, 4).map((f) => (
            <div 
              key={f.id}
              onClick={() => handleNavigate('facility-detail', { facilityId: f.id })}
              className="group bg-white rounded-2xl overflow-hidden border border-slate-200/90 shadow-sm hover:shadow-lg hover:border-brand-300 transition-all cursor-pointer flex flex-col justify-between"
            >
              <div>
                <div className="relative h-44 overflow-hidden bg-slate-100">
                  <img 
                    src={f.image_url || "https://images.unsplash.com/photo-1506521781263-d8422e82f27a?auto=format&fit=crop&w=800&q=80"} 
                    alt={f.name}
                    className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" 
                  />
                  <div className="absolute top-3 left-3 bg-white/95 backdrop-blur-sm px-2.5 py-1 rounded-lg text-[10px] font-bold text-navy-900 shadow-sm">
                    {f.city}
                  </div>
                  <div className="absolute top-3 right-3 bg-emerald-600 text-white px-2 py-0.5 rounded-lg text-[10px] font-bold shadow-sm flex items-center space-x-1">
                    <Star className="w-3 h-3 fill-white" />
                    <span>{f.rating}</span>
                  </div>
                </div>

                <div className="p-4 space-y-2">
                  <h3 className="font-bold text-sm text-navy-900 group-hover:text-brand-600 transition-colors line-clamp-1">
                    {f.name}
                  </h3>
                  <p className="text-xs text-slate-500 line-clamp-1 flex items-center space-x-1">
                    <MapPin className="w-3 h-3 flex-shrink-0" />
                    <span>{f.address}</span>
                  </p>
                  <div className="flex flex-wrap gap-1 pt-1">
                    {f.amenities.slice(0, 2).map((a, i) => (
                      <span key={i} className="text-[10px] font-medium px-2 py-0.5 rounded bg-slate-100 text-slate-600">
                        {a}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              <div className="p-4 pt-0 border-t border-slate-100 mt-2 flex items-center justify-between text-xs">
                <div>
                  <span className="font-extrabold text-navy-900 text-sm">₹{f.hourly_rate}</span>
                  <span className="text-[10px] text-slate-500"> / hr</span>
                </div>
                <div className="flex items-center space-x-1 text-emerald-600 font-bold text-[11px]">
                  <span>{f.available_slots} bays free</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* OS Concurrency Technology Callout */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="bg-gradient-to-r from-navy-900 via-navy-950 to-brand-900 rounded-3xl p-8 sm:p-12 text-white shadow-xl flex flex-col md:flex-row items-center justify-between gap-8">
          <div className="space-y-3 max-w-xl">
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-brand-500/20 text-brand-300 text-xs font-bold">
              <Shield className="w-3.5 h-3.5" />
              <span>Real Operating Systems Concurrency Engine</span>
            </div>
            <h2 className="text-2xl sm:text-3xl font-extrabold tracking-tight">
              Powered by True OS Synchronization
            </h2>
            <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">
              Behind ParkFlow's seamless consumer experience is genuine Operating Systems computer science: Mutex locks preventing race conditions, Counting Semaphores capping physical capacity, Priority Queues clearing emergency ambulances, and Banker's Algorithm preventing fleet deadlocks.
            </p>
          </div>
          <div>
            <button
              onClick={() => handleNavigate('os-lab')}
              className="px-6 py-3.5 rounded-xl bg-white text-navy-900 hover:bg-slate-100 font-extrabold text-sm shadow-lg transition-all flex items-center space-x-2"
            >
              <span>Explore OS Concurrency Lab</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </section>

    </div>
  );
};
