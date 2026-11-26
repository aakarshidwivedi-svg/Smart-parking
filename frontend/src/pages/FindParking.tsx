import React, { useState } from 'react';
import { 
  Search, MapPin, SlidersHorizontal, Zap, ShieldCheck, 
  Clock, Navigation, CheckCircle2, ChevronRight, Car, Compass, IndianRupee, Eye, Map as MapIcon, Grid
} from 'lucide-react';
import { CustomerMapView } from '../components/CustomerMapView';
import { demoFacilities } from '../data/demoFacilities';

interface FindParkingProps {
  initialCity?: string;
}

export const FindParking: React.FC<FindParkingProps> = ({ initialCity = 'all' }) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCity, setSelectedCity] = useState<string>(initialCity);
  const [evOnly, setEvOnly] = useState(false);
  const [sortBy, setSortBy] = useState<'distance' | 'price_asc' | 'price_desc' | 'availability'>('distance');
  const [selectedFacilityId, setSelectedFacilityId] = useState<number | null>(demoFacilities[0]?.id ?? null);
  const [viewMode, setViewMode] = useState<'split' | 'fullscreen_map'>('split');

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
  };

  const query = searchQuery.trim().toLowerCase();
  const sortedFacilities = demoFacilities
    .filter((facility) => selectedCity === 'all' || facility.city === selectedCity)
    .filter((facility) => !evOnly || facility.has_ev_charging)
    .filter((facility) => !query || `${facility.name} ${facility.city} ${facility.address}`.toLowerCase().includes(query))
    .sort((a, b) => {
      if (sortBy === 'distance') return a.distance_km - b.distance_km;
      if (sortBy === 'price_asc') return a.base_hourly_rate - b.base_hourly_rate;
      if (sortBy === 'price_desc') return b.base_hourly_rate - a.base_hourly_rate;
      if (sortBy === 'availability') return b.available_slots - a.available_slots;
      return 0;
    });
  const selectedFacilityMap = sortedFacilities.find((facility) => facility.id === selectedFacilityId) ?? sortedFacilities[0] ?? null;

  const cities = [
    { id: 'all', label: 'All Cities' },
    { id: 'Mumbai', label: 'Mumbai' },
    { id: 'Bengaluru', label: 'Bengaluru' },
    { id: 'New Delhi', label: 'New Delhi' },
    { id: 'Gurugram', label: 'Gurugram' },
  ];

  return (
    <div className="min-h-screen bg-slate-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        
        {/* Header Breadcrumb & Title */}
        <div className="mb-6">
          <div className="flex items-center text-xs font-semibold text-slate-500 uppercase tracking-wider space-x-2 mb-2">
            <span>ParkFlow Network</span>
            <span>/</span>
            <span className="text-emerald-700">Explore Sample Parking Hubs</span>
          </div>
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
            <div>
              <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
                Explore Parking in Prime Tech Hubs
              </h1>
              <p className="text-slate-600 text-sm mt-1">
                Browse illustrative sample locations, amenities, and rates. Figures are not live availability.
              </p>
            </div>
            
            {/* View Mode Toggle */}
            <div className="flex items-center space-x-2 bg-white p-1 rounded-xl border border-slate-200 shadow-xs text-xs font-bold">
              <button
                onClick={() => setViewMode('split')}
                className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg transition-all ${
                  viewMode === 'split'
                    ? 'bg-blue-600 text-white shadow-xs'
                    : 'text-slate-600 hover:bg-slate-100'
                }`}
              >
                <Grid className="w-3.5 h-3.5" />
                <span>List + Map</span>
              </button>
              <button
                onClick={() => setViewMode('fullscreen_map')}
                className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg transition-all ${
                  viewMode === 'fullscreen_map'
                    ? 'bg-blue-600 text-white shadow-xs'
                    : 'text-slate-600 hover:bg-slate-100'
                }`}
              >
                <MapIcon className="w-3.5 h-3.5" />
                <span>Full OpenStreetMap</span>
              </button>
            </div>
          </div>
        </div>

        {/* Search & Filter Bar */}
        <div className="bg-white p-4 rounded-2xl border border-slate-200/80 shadow-sm mb-8 space-y-4">
          <form onSubmit={handleSearchSubmit} className="flex flex-col md:flex-row gap-3">
            <div className="relative flex-1">
              <Search className="w-5 h-5 absolute left-3.5 top-3.5 text-slate-400" />
              <input
                type="text"
                placeholder="Search by facility name, tech park, metro station, or street..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-11 pr-4 py-3 bg-slate-50/70 border border-slate-200 rounded-xl text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white text-sm"
              />
            </div>
            <button
              type="submit"
              className="px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-xl text-sm transition-colors shadow-sm shadow-blue-500/20 flex items-center justify-center space-x-2"
            >
              <Search className="w-4 h-4" />
              <span>Search Hubs</span>
            </button>
          </form>

          {/* Secondary Filter Chips */}
          <div className="flex flex-wrap items-center justify-between gap-4 pt-3 border-t border-slate-100">
            {/* City Tabs */}
            <div className="flex flex-wrap items-center gap-1.5">
              <span className="text-xs font-semibold text-slate-500 mr-2 flex items-center">
                <MapPin className="w-3.5 h-3.5 mr-1" /> City:
              </span>
              {cities.map((city) => (
                <button
                  key={city.id}
                  onClick={() => setSelectedCity(city.id)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                    selectedCity === city.id
                      ? 'bg-slate-900 text-white shadow-sm'
                      : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                  }`}
                >
                  {city.label}
                </button>
              ))}
            </div>

            {/* Quick Filters & Sorting */}
            <div className="flex items-center gap-3">
              <button
                onClick={() => setEvOnly(!evOnly)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center space-x-1.5 border transition-all ${
                  evOnly
                    ? 'bg-emerald-50 border-emerald-300 text-emerald-700'
                    : 'bg-white border-slate-200 text-slate-600 hover:bg-slate-50'
                }`}
              >
                <Zap className={`w-3.5 h-3.5 ${evOnly ? 'text-emerald-700 fill-emerald-700' : 'text-slate-400'}`} />
                <span>EV Fast Charging Only</span>
              </button>

              <div className="flex items-center space-x-1 text-xs text-slate-500">
                <SlidersHorizontal className="w-3.5 h-3.5 text-slate-400" />
                <span>Sort by:</span>
                <select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value as any)}
                  className="bg-transparent font-semibold text-slate-800 border-none focus:outline-none cursor-pointer"
                >
                  <option value="distance">Nearest Distance</option>
                  <option value="availability">Highest Available Slots</option>
                  <option value="price_asc">Price: Low to High</option>
                  <option value="price_desc">Price: High to Low</option>
                </select>
              </div>
            </div>
          </div>
        </div>

        {/* View Mode 1: Full-Screen OpenStreetMap */}
        {viewMode === 'fullscreen_map' && (
          <div className="mb-8">
            <CustomerMapView
              facilities={sortedFacilities}
              selectedFacilityId={selectedFacilityMap?.id}
              onSelectFacility={setSelectedFacilityId}
            />
          </div>
        )}

        {/* View Mode 2: Split View (List 7 cols + Leaflet Map 5 cols) */}
        {viewMode === 'split' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            
            {/* Facility List (7 cols) */}
            <div className="lg:col-span-7 space-y-4">
              <div className="flex items-center justify-between text-xs text-slate-500 px-1">
                <span>Showing <strong>{sortedFacilities.length}</strong> sample parking hubs</span>
                <span>Illustrative information only</span>
              </div>

              {sortedFacilities.length === 0 ? (
                <div className="p-12 text-center bg-white rounded-2xl border border-slate-200">
                  <Car className="w-12 h-12 text-slate-300 mx-auto mb-3" />
                  <h3 className="text-base font-bold text-slate-800 mb-1">No parking hubs match your criteria</h3>
                  <p className="text-xs text-slate-500 mb-4">Try clearing filters or changing city search parameters.</p>
                  <button
                    onClick={() => { setSelectedCity('all'); setEvOnly(false); setSearchQuery(''); }}
                    className="px-4 py-2 bg-slate-900 text-white rounded-xl text-xs font-semibold"
                  >
                    Reset All Filters
                  </button>
                </div>
              ) : (
                sortedFacilities.map((facility) => {
                  const isSelected = selectedFacilityMap?.id === facility.id;
                  const occupancyRate = Math.round(((facility.total_slots - facility.available_slots) / facility.total_slots) * 100);

                  return (
                    <div
                      key={facility.id}
                      onClick={() => setSelectedFacilityId(facility.id)}
                      className={`bg-white rounded-2xl p-5 border transition-all cursor-pointer relative overflow-hidden ${
                        isSelected 
                          ? 'border-blue-600 shadow-md ring-2 ring-blue-500/10' 
                          : 'border-slate-200 hover:border-slate-300 hover:shadow-sm'
                      }`}
                    >
                      <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                        
                        {/* Facility Core Info */}
                        <div className="space-y-2 flex-1">
                          <div className="flex items-center space-x-2">
                            <span className="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase tracking-wide bg-blue-50 text-blue-700 border border-blue-100">
                              {facility.city}
                            </span>
                            {facility.has_ev_charging && (
                              <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-100 flex items-center space-x-1">
                                <Zap className="w-3 h-3 fill-emerald-600" />
                                <span>EV Supercharge</span>
                              </span>
                            )}
                            <span className="text-xs text-slate-400">• {facility.distance_km} km away</span>
                          </div>

                          <div>
                            <h3 className="text-lg font-bold text-slate-900 hover:text-blue-600 transition-colors">
                              {facility.name}
                            </h3>
                            <p className="text-xs text-slate-500 flex items-center mt-0.5">
                              <MapPin className="w-3.5 h-3.5 mr-1 text-slate-400 shrink-0" />
                              {facility.address}
                            </p>
                          </div>

                          {/* Facility Feature Badges */}
                          <div className="flex flex-wrap gap-1.5 pt-1">
                            <span className="text-[11px] px-2 py-0.5 bg-slate-50 text-slate-600 rounded-md border border-slate-100 flex items-center">
                              <Clock className="w-3 h-3 mr-1 text-slate-400" /> {facility.operating_hours || facility.opening_hours}
                            </span>
                            <span className="text-[11px] px-2 py-0.5 bg-slate-50 text-slate-600 rounded-md border border-slate-100 flex items-center">
                              <ShieldCheck className="w-3 h-3 mr-1 text-emerald-600" /> 24/7 CCTV & Guards
                            </span>
                          </div>
                        </div>

                        {/* Pricing & Availability Card */}
                        <div className="sm:text-right shrink-0 flex sm:flex-col justify-between items-end border-t sm:border-t-0 pt-3 sm:pt-0 border-slate-100">
                          <div>
                            <div className="text-xl font-extrabold text-slate-900 flex items-center sm:justify-end">
                              <IndianRupee className="w-4 h-4 mr-0.5 text-slate-700" />
                              <span>{facility.base_hourly_rate || facility.hourly_rate}</span>
                              <span className="text-xs text-slate-500 font-normal ml-1">/ hour</span>
                            </div>
                            <div className="text-[11px] text-slate-500 mt-0.5">
                              ₹{facility.daily_max_rate || facility.max_daily_rate} daily cap
                            </div>
                          </div>

                          <div className="mt-3">
                            <div className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                              <span className="w-2 h-2 rounded-full bg-emerald-700 mr-1.5 animate-pulse"></span>
                              <span>{facility.available_slots} slots available</span>
                            </div>
                            <div className="text-[10px] text-slate-500 mt-1">
                              {occupancyRate}% full ({facility.total_slots} total bays)
                            </div>
                          </div>
                        </div>
                      </div>

                      {/* Bottom CTA Row */}
                      <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between">
                        <div className="flex items-center text-xs text-slate-500 space-x-3">
                          <span className="flex items-center text-amber-500 font-bold">
                            ★ {facility.rating}
                          </span>
                          <span>•</span>
                          <span>Multi-Level Covered</span>
                        </div>
                        
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            setSelectedFacilityId(facility.id);
                          }}
                          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-bold transition-colors shadow-sm flex items-center space-x-1.5 group"
                        >
                          <span>Show on map</span>
                          <ChevronRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
                        </button>
                      </div>
                    </div>
                  );
                })
              )}
            </div>

            {/* Interactive Geographical Leaflet OpenStreetMap View (5 cols) */}
            <div className="lg:col-span-5 sticky top-20">
              <CustomerMapView
                facilities={sortedFacilities}
                selectedFacilityId={selectedFacilityMap?.id}
                onSelectFacility={setSelectedFacilityId}
              />
            </div>

          </div>
        )}

      </div>
    </div>
  );
};
