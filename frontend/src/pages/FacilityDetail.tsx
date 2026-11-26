import React, { useState, useEffect } from 'react';
import { 
  ArrowLeft, MapPin, Zap, ShieldCheck, Clock, 
  IndianRupee, Lock, CheckCircle2, AlertCircle, Car, Info, Sparkles 
} from 'lucide-react';
import { api } from '../api/client';
import { Facility, Slot, Vehicle } from '../types';
import { useAuth } from '../context/AuthContext';
import { SlotGrid } from '../components/SlotGrid';
import { PaymentModal } from '../components/PaymentModal';

interface FacilityDetailProps {
  facilityId: number;
  onBack: () => void;
  onReservationSuccess: (bookingCode: string) => void;
  onRequireLogin: () => void;
}

export const FacilityDetail: React.FC<FacilityDetailProps> = ({
  facilityId,
  onBack,
  onReservationSuccess,
  onRequireLogin,
}) => {
  const { user, isAuthenticated } = useAuth();
  const [facility, setFacility] = useState<Facility | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedSlotId, setSelectedSlotId] = useState<number | null>(null);
  const [selectedTypeFilter, setSelectedTypeFilter] = useState<string>('all');
  
  // Booking Form State
  const [durationHours, setDurationHours] = useState<number>(2);
  const [licensePlate, setLicensePlate] = useState<string>('');
  const [userVehicles, setUserVehicles] = useState<Vehicle[]>([]);
  const [submitting, setSubmitting] = useState(false);
  const [bookingError, setBookingError] = useState<string | null>(null);

  // Payment Modal State
  const [showPaymentModal, setShowPaymentModal] = useState(false);
  const [pendingReservation, setPendingReservation] = useState<any>(null);

  useEffect(() => {
    loadFacilityData();
    if (isAuthenticated) {
      loadVehicles();
    }
  }, [facilityId, isAuthenticated]);

  const loadFacilityData = async () => {
    try {
      setLoading(true);
      const data = await api.getFacility(facilityId);
      setFacility(data);
      // Auto-select first available slot if none selected
      if (data.slots && data.slots.length > 0) {
        const firstAvail = data.slots.find((s: Slot) => s.status === 'available');
        if (firstAvail) setSelectedSlotId(firstAvail.id);
      }
    } catch (err) {
      console.error('Failed to load facility detail:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadVehicles = async () => {
    try {
      const v = await api.getVehicles();
      setUserVehicles(v);
      if (v.length > 0 && !licensePlate) {
        setLicensePlate(v[0].license_plate);
      }
    } catch (err) {
      console.error('Failed to load user vehicles:', err);
    }
  };

  const selectedSlot = facility?.slots?.find((s) => s.id === selectedSlotId);

  // Filter slots for grid
  const filteredSlots = (facility?.slots || []).filter((slot) => {
    if (selectedTypeFilter === 'all') return true;
    return slot.slot_type === selectedTypeFilter;
  });

  // Calculate pricing breakdown
  const hourlyRate = (facility?.base_hourly_rate || 50) * (facility?.peak_multiplier || 1.0);
  const baseFare = hourlyRate * durationHours;
  const platformFee = 15;
  const totalAmount = Math.min(baseFare + platformFee, (facility?.daily_max_rate || 350) + platformFee);

  const handleInitiateBooking = async (e: React.FormEvent) => {
    e.preventDefault();
    setBookingError(null);

    if (!isAuthenticated) {
      onRequireLogin();
      return;
    }

    if (!selectedSlotId) {
      setBookingError('Please choose an available parking bay from the layout grid.');
      return;
    }

    if (!licensePlate.trim()) {
      setBookingError('Please provide a vehicle license plate number.');
      return;
    }

    setSubmitting(true);
    try {
      // Step 1: Create atomic reservation with backend lock
      const startTime = new Date();
      const endTime = new Date(startTime.getTime() + durationHours * 3600 * 1000);

      const reservation = await api.createReservation({
        slot_id: selectedSlotId,
        license_plate: licensePlate.trim().toUpperCase(),
        start_time: startTime.toISOString(),
        end_time: endTime.toISOString(),
        duration_hours: durationHours,
      });

      setPendingReservation(reservation);
      setShowPaymentModal(true);
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Atomic allocation failed: Bay was just locked by another concurrent session.';
      setBookingError(msg);
    } finally {
      setSubmitting(false);
    }
  };

  const handlePaymentSuccess = (payment: any) => {
    setShowPaymentModal(false);
    if (pendingReservation) {
      onReservationSuccess(pendingReservation.booking_code);
    }
  };

  if (loading || !facility) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center p-6">
        <div className="text-center">
          <div className="animate-spin w-10 h-10 border-4 border-blue-600 border-t-transparent rounded-full mx-auto mb-4"></div>
          <p className="text-sm font-semibold text-slate-700">Loading Facility Bay Architecture & Sensors...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        
        {/* Back navigation & Hub Status */}
        <div className="flex items-center justify-between mb-6">
          <button
            onClick={onBack}
            className="inline-flex items-center space-x-2 text-xs font-bold text-slate-600 hover:text-blue-600 transition-colors bg-white px-3.5 py-2 rounded-xl border border-slate-200 shadow-sm"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Back to All Hubs</span>
          </button>

          <div className="flex items-center space-x-3 text-xs">
            <span className="flex items-center space-x-1.5 px-3 py-1 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-semibold">
              <span className="w-2 h-2 rounded-full bg-emerald-700 animate-pulse"></span>
              <span>Gate 1 & Gate 2 Telemetry Connected</span>
            </span>
          </div>
        </div>

        {/* Facility Header Card */}
        <div className="bg-white rounded-2xl border border-slate-200/90 p-6 shadow-sm mb-8">
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
            <div className="space-y-2">
              <div className="flex items-center space-x-2">
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase bg-blue-50 text-blue-700 border border-blue-100">
                  {facility.city}
                </span>
                <span className="text-xs text-amber-500 font-bold flex items-center">
                  ★ {facility.rating} Rating
                </span>
                {facility.has_ev_charging && (
                  <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-100 flex items-center space-x-1">
                    <Zap className="w-3 h-3 fill-emerald-600" />
                    <span>Fast EV Chargers Available</span>
                  </span>
                )}
              </div>

              <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
                {facility.name}
              </h1>

              <p className="text-xs sm:text-sm text-slate-600 flex items-center">
                <MapPin className="w-4 h-4 mr-1 text-slate-400 shrink-0" />
                {facility.address}
              </p>
            </div>

            {/* Quick Metrics Bar */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 bg-slate-50/80 p-3.5 rounded-xl border border-slate-100">
              <div className="text-center px-2">
                <div className="text-[10px] uppercase font-bold text-slate-400">Rate / Hr</div>
                <div className="text-base font-extrabold text-slate-900">₹{facility.base_hourly_rate}</div>
              </div>
              <div className="text-center px-2">
                <div className="text-[10px] uppercase font-bold text-slate-400">Available</div>
                <div className="text-base font-extrabold text-emerald-700">{facility.available_slots} / {facility.total_slots}</div>
              </div>
              <div className="text-center px-2">
                <div className="text-[10px] uppercase font-bold text-slate-400">Daily Cap</div>
                <div className="text-base font-extrabold text-slate-900">₹{facility.daily_max_rate}</div>
              </div>
              <div className="text-center px-2">
                <div className="text-[10px] uppercase font-bold text-slate-400">Hours</div>
                <div className="text-xs font-bold text-slate-700 mt-0.5">{facility.operating_hours}</div>
              </div>
            </div>
          </div>
        </div>

        {/* Main Workspace: Interactive Bay Grid (Left 8) + Booking Checkout (Right 4) */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          
          {/* Interactive Layout Area (8 cols) */}
          <div className="lg:col-span-8 space-y-6">
            
            {/* Filter Pills for Bay Types */}
            <div className="bg-white p-4 rounded-2xl border border-slate-200/80 shadow-sm flex flex-wrap items-center justify-between gap-3">
              <div className="text-xs font-bold text-slate-700 uppercase tracking-wider">
                Filter Parking Bays:
              </div>
              <div className="flex flex-wrap gap-1.5">
                {[
                  { id: 'all', label: 'All Bays' },
                  { id: 'regular', label: 'Standard Car' },
                  { id: 'ev', label: '⚡ EV Charging' },
                  { id: 'accessible', label: '♿ Accessible' },
                  { id: 'bike', label: '🏍️ Two Wheeler' },
                ].map((type) => (
                  <button
                    key={type.id}
                    onClick={() => setSelectedTypeFilter(type.id)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                      selectedTypeFilter === type.id
                        ? 'bg-slate-900 text-white shadow-sm'
                        : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                    }`}
                  >
                    {type.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Visual Slot Grid Component */}
            <SlotGrid
              slots={filteredSlots}
              selectedSlotId={selectedSlotId}
              onSelectSlot={(slot) => setSelectedSlotId(slot.id)}
            />

            {/* Concurrency Architecture Notice */}
            <div className="bg-blue-50/70 border border-blue-200/60 rounded-2xl p-4 flex items-start space-x-3.5">
              <Lock className="w-5 h-5 text-blue-600 shrink-0 mt-0.5" />
              <div className="text-xs text-blue-900 leading-relaxed">
                <span className="font-bold">Concurrency & Mutual Exclusion Protection:</span> Every bay reservation executes through an OS-level atomic Mutex Lock. When multiple drivers attempt to select or confirm the same bay simultaneously, ParkFlow guarantees zero race conditions and zero double bookings.
              </div>
            </div>

          </div>

          {/* Sticky Reservation & Checkout Card (4 cols) */}
          <div className="lg:col-span-4 sticky top-20">
            <div className="bg-white rounded-2xl border border-slate-200/90 shadow-md p-6 space-y-5">
              
              <div className="border-b border-slate-100 pb-4">
                <span className="text-[10px] font-extrabold uppercase tracking-wider text-blue-600">
                  Instant Bay Lock
                </span>
                <h3 className="text-lg font-bold text-slate-900 mt-0.5">
                  Confirm Reservation
                </h3>
              </div>

              {/* Selected Bay Highlight */}
              {selectedSlot ? (
                <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-200/80 flex items-center justify-between">
                  <div>
                    <div className="text-[10px] font-bold text-slate-400 uppercase">Selected Bay</div>
                    <div className="text-xl font-black text-slate-900 flex items-center space-x-2">
                      <span>{selectedSlot.slot_number}</span>
                      <span className="text-xs font-medium px-2 py-0.5 rounded-md bg-white border border-slate-200 text-slate-600 uppercase">
                        Floor {selectedSlot.floor}
                      </span>
                    </div>
                  </div>
                  <div className="text-right">
                    <span className="inline-block px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-100 text-emerald-800">
                      {selectedSlot.slot_type.toUpperCase()}
                    </span>
                    <div className="text-[10px] text-slate-500 mt-1">₹{selectedSlot.hourly_rate}/hr</div>
                  </div>
                </div>
              ) : (
                <div className="p-4 bg-amber-50 rounded-xl border border-amber-200 text-amber-800 text-xs flex items-center space-x-2">
                  <AlertCircle className="w-4 h-4 shrink-0" />
                  <span>Please click an available (green) bay on the layout map.</span>
                </div>
              )}

              {/* Form: Vehicle & Duration */}
              <form onSubmit={handleInitiateBooking} className="space-y-4">
                
                {/* Vehicle Plate */}
                <div>
                  <label className="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1.5">
                    Vehicle License Plate
                  </label>
                  <div className="relative">
                    <Car className="w-4 h-4 absolute left-3 top-3 text-slate-400" />
                    <input
                      type="text"
                      placeholder="e.g. MH-02-CD-5678"
                      value={licensePlate}
                      onChange={(e) => setLicensePlate(e.target.value)}
                      className="w-full pl-9 pr-3 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm font-bold text-slate-900 tracking-wider placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-white uppercase"
                      required
                    />
                  </div>

                  {/* Registered Vehicle Quick Select */}
                  {userVehicles.length > 0 && (
                    <div className="mt-2 flex items-center space-x-1.5 overflow-x-auto py-1">
                      <span className="text-[10px] text-slate-400 shrink-0">Saved:</span>
                      {userVehicles.map((v) => (
                        <button
                          key={v.id}
                          type="button"
                          onClick={() => setLicensePlate(v.license_plate)}
                          className="px-2 py-0.5 bg-slate-100 hover:bg-slate-200 rounded text-[10px] font-bold text-slate-700 whitespace-nowrap"
                        >
                          {v.license_plate}
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                {/* Duration Slider / Selector */}
                <div>
                  <div className="flex items-center justify-between text-xs mb-1.5">
                    <label className="font-bold text-slate-700 uppercase tracking-wide">
                      Parking Duration
                    </label>
                    <span className="font-black text-blue-600">{durationHours} Hours</span>
                  </div>

                  <div className="grid grid-cols-4 gap-1.5">
                    {[1, 2, 4, 8].map((h) => (
                      <button
                        key={h}
                        type="button"
                        onClick={() => setDurationHours(h)}
                        className={`py-1.5 rounded-lg text-xs font-bold transition-all ${
                          durationHours === h
                            ? 'bg-blue-600 text-white shadow-sm'
                            : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                        }`}
                      >
                        {h}h
                      </button>
                    ))}
                  </div>
                </div>

                {/* Fare Summary Breakdown */}
                <div className="pt-3 border-t border-slate-100 space-y-1.5 text-xs">
                  <div className="flex justify-between text-slate-500">
                    <span>Base Duration ({durationHours}h × ₹{hourlyRate})</span>
                    <span>₹{baseFare}</span>
                  </div>
                  <div className="flex justify-between text-slate-500">
                    <span>Sensor Telemetry & Fee</span>
                    <span>₹{platformFee}</span>
                  </div>
                  <div className="flex justify-between text-sm font-black text-slate-900 pt-2 border-t border-slate-100">
                    <span>Total Amount Payable</span>
                    <span className="text-blue-600">₹{totalAmount}</span>
                  </div>
                </div>

                {bookingError && (
                  <div className="p-3 bg-rose-50 border border-rose-200 rounded-xl text-rose-700 text-xs flex items-center space-x-2">
                    <AlertCircle className="w-4 h-4 shrink-0" />
                    <span>{bookingError}</span>
                  </div>
                )}

                {/* Submit CTA */}
                <button
                  type="submit"
                  disabled={submitting || !selectedSlotId || selectedSlot?.status !== 'available'}
                  className={`w-full py-3.5 rounded-xl font-bold text-xs uppercase tracking-wider text-white shadow-md transition-all flex items-center justify-center space-x-2 ${
                    submitting || !selectedSlotId || selectedSlot?.status !== 'available'
                      ? 'bg-slate-300 cursor-not-allowed text-slate-500'
                      : 'bg-blue-600 hover:bg-blue-700 shadow-blue-500/25'
                  }`}
                >
                  {submitting ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      <span>Acquiring Lock & Reserving...</span>
                    </>
                  ) : (
                    <>
                      <CheckCircle2 className="w-4 h-4" />
                      <span>Lock Bay & Pay ₹{totalAmount}</span>
                    </>
                  )}
                </button>

                <p className="text-[10px] text-center text-slate-400">
                  Instant free cancellation up to 15 minutes before arrival time.
                </p>

              </form>

            </div>
          </div>

        </div>

      </div>

      {/* Simulated Payment Gateway Modal */}
      {showPaymentModal && pendingReservation && (
        <PaymentModal
          reservationId={pendingReservation.id}
          amount={totalAmount}
          facilityName={facility.name}
          slotNumber={selectedSlot?.slot_number || ''}
          durationHours={durationHours}
          onSuccess={handlePaymentSuccess}
          onClose={() => setShowPaymentModal(false)}
        />
      )}

    </div>
  );
};
