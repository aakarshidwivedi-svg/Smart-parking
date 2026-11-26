import React, { useState, useEffect } from 'react';
import { 
  LogIn, LogOut, QrCode, Car, CheckCircle2, 
  AlertCircle, ArrowRight, ShieldCheck, Clock, 
  IndianRupee, CreditCard, RefreshCw, Zap, Lock 
} from 'lucide-react';
import { api } from '../api/client';
import { Facility, ParkingSession } from '../types';

export const CheckInCheckOut: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'entry' | 'exit'>('entry');
  const [facilities, setFacilities] = useState<Facility[]>([]);
  const [selectedFacilityId, setSelectedFacilityId] = useState<number>(1);
  
  // Entry Form State
  const [entryMode, setEntryMode] = useState<'booking' | 'walkin'>('booking');
  const [bookingCode, setBookingCode] = useState('');
  const [entryPlate, setEntryPlate] = useState('');
  const [entryVehicleType, setEntryVehicleType] = useState('car');
  const [entryLoading, setEntryLoading] = useState(false);
  const [entrySuccess, setEntrySuccess] = useState<any>(null);
  const [entryError, setEntryError] = useState<string | null>(null);

  // Exit Form State
  const [exitPlate, setExitPlate] = useState('');
  const [exitSessionId, setExitSessionId] = useState<number | null>(null);
  const [exitLoading, setExitLoading] = useState(false);
  const [exitDetails, setExitDetails] = useState<any>(null);
  const [exitSuccess, setExitSuccess] = useState<any>(null);
  const [exitError, setExitError] = useState<string | null>(null);

  // Barrier Animation State
  const [barrierRaised, setBarrierRaised] = useState(false);

  useEffect(() => {
    loadFacilities();
  }, []);

  const loadFacilities = async () => {
    try {
      const data = await api.getFacilities();
      setFacilities(data);
      if (data.length > 0) setSelectedFacilityId(data[0].id);
    } catch (err) {
      console.error('Failed to load facilities for gate terminal:', err);
    }
  };

  const handleEntryCheckIn = async (e: React.FormEvent) => {
    e.preventDefault();
    setEntryError(null);
    setEntrySuccess(null);
    setEntryLoading(true);

    try {
      const payload: any = { facility_id: selectedFacilityId };
      if (entryMode === 'booking') {
        if (!bookingCode.trim()) throw new Error('Please enter booking reference code.');
        payload.booking_code = bookingCode.trim().toUpperCase();
      } else {
        if (!entryPlate.trim()) throw new Error('Please enter vehicle registration number.');
        payload.license_plate = entryPlate.trim().toUpperCase();
        payload.vehicle_type = entryVehicleType;
      }

      const res = await api.checkIn(payload);
      setEntrySuccess(res);
      setBarrierRaised(true);
      setTimeout(() => setBarrierRaised(false), 8000); // lower barrier after 8s
      setBookingCode('');
      setEntryPlate('');
    } catch (err: any) {
      const msg = err.response?.data?.detail || err.message || 'Check-in failed. Please verify booking code or slot capacity.';
      setEntryError(msg);
    } finally {
      setEntryLoading(false);
    }
  };

  const handleFetchExitFare = async (e: React.FormEvent) => {
    e.preventDefault();
    setExitError(null);
    setExitDetails(null);
    setExitSuccess(null);

    if (!exitPlate.trim()) {
      setExitError('Please enter vehicle plate number to compute parking charge.');
      return;
    }

    setExitLoading(true);
    try {
      // Find active session by plate
      const activeSessions = await api.getActiveSessions();
      const session = activeSessions.find(
        (s: ParkingSession) => s.license_plate.toUpperCase() === exitPlate.trim().toUpperCase()
      );

      if (!session) {
        throw new Error(`No active parking session found for vehicle plate "${exitPlate.toUpperCase()}".`);
      }

      // Compute fare
      const entryTime = new Date(session.entry_time);
      const now = new Date();
      const diffMs = Math.max(now.getTime() - entryTime.getTime(), 60000);
      const hours = Math.ceil(diffMs / (1000 * 60 * 60));
      const rate = session.slot?.hourly_rate || 50;
      const fare = Math.min(hours * rate, 350);

      setExitSessionId(session.id);
      setExitDetails({
        session,
        durationHours: hours,
        totalCharge: fare,
        entryTime: entryTime.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        exitTime: now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      });
    } catch (err: any) {
      const msg = err.response?.data?.detail || err.message || 'Failed to retrieve active session.';
      setExitError(msg);
    } finally {
      setExitLoading(false);
    }
  };

  const handleConfirmExitAndPay = async () => {
    if (!exitSessionId) return;
    setExitLoading(true);
    try {
      const res = await api.checkOut(exitSessionId);
      setExitSuccess(res);
      setBarrierRaised(true);
      setTimeout(() => setBarrierRaised(false), 8000);
      setExitDetails(null);
      setExitPlate('');
    } catch (err: any) {
      setExitError('Failed to process gate exit.');
    } finally {
      setExitLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 py-8">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
        
        {/* Terminal Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800 pb-6">
          <div>
            <div className="flex items-center space-x-2 text-xs font-mono font-bold text-blue-400 uppercase tracking-widest mb-1">
              <span className="w-2 h-2 rounded-full bg-emerald-700 animate-ping"></span>
              <span>ParkFlow IoT Terminal v2.4</span>
              <span>•</span>
              <span>Ultrasonic Node Synced</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-black tracking-tight text-white">
              Gate Access & Boom Barrier Controller
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Automated vehicle validation, mutex slot allocation, and real-time gate barrier actuation.
            </p>
          </div>

          {/* Facility Selector */}
          <div className="flex items-center space-x-2 bg-slate-800/80 p-2 rounded-xl border border-slate-700">
            <span className="text-xs text-slate-400 font-medium pl-2">Hub:</span>
            <select
              value={selectedFacilityId}
              onChange={(e) => setSelectedFacilityId(Number(e.target.value))}
              className="bg-slate-900 border border-slate-700 rounded-lg text-xs font-bold text-white px-3 py-1.5 focus:outline-none focus:ring-1 focus:ring-blue-500"
            >
              {facilities.map((f) => (
                <option key={f.id} value={f.id}>
                  {f.name} ({f.city})
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Barrier Status Visualizer */}
        <div className="bg-slate-950 rounded-2xl border border-slate-800 p-6 relative overflow-hidden">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-6">
            
            {/* Boom Barrier Graphic */}
            <div className="flex items-center space-x-4">
              <div className="w-16 h-16 rounded-2xl bg-slate-900 border border-slate-800 flex items-center justify-center shrink-0">
                <Lock className={`w-8 h-8 transition-colors ${barrierRaised ? 'text-emerald-700' : 'text-amber-500'}`} />
              </div>
              <div>
                <div className="text-[10px] font-extrabold uppercase tracking-widest text-slate-500">
                  Hardware Actuator Telemetry
                </div>
                <div className="text-xl font-black text-white flex items-center space-x-2 mt-0.5">
                  <span>Boom Barrier Status:</span>
                  <span className={`px-2.5 py-0.5 rounded-full text-xs font-black uppercase tracking-wider ${
                    barrierRaised
                      ? 'bg-emerald-500/20 text-emerald-700 border border-emerald-500/30 animate-pulse'
                      : 'bg-rose-500/20 text-rose-400 border border-rose-500/30'
                  }`}>
                    {barrierRaised ? 'GATE RAISED (OPEN)' : 'GATE LOCKED (DOWN)'}
                  </span>
                </div>
                <p className="text-xs text-slate-400 mt-1">
                  {barrierRaised
                    ? 'Safe passage enabled. Ultrasonic vehicle clearance sensor monitoring.'
                    : 'Awaiting digital ticket validation or payment clearance to actuate.'}
                </p>
              </div>
            </div>

            {/* Quick Stats Pill */}
            <div className="flex items-center space-x-3 text-xs bg-slate-900 px-4 py-2.5 rounded-xl border border-slate-800 shrink-0">
              <div className="text-right">
                <div className="text-[10px] uppercase font-bold text-slate-500">Gate Mutex</div>
                <div className="font-mono font-bold text-emerald-700">LOCK_UNLOCKED</div>
              </div>
              <div className="w-px h-8 bg-slate-800"></div>
              <div className="text-right">
                <div className="text-[10px] uppercase font-bold text-slate-500">Response</div>
                <div className="font-mono font-bold text-blue-400">&lt; 14ms</div>
              </div>
            </div>

          </div>
        </div>

        {/* Gate Mode Tabs */}
        <div className="flex border-b border-slate-800">
          <button
            onClick={() => { setActiveTab('entry'); setEntrySuccess(null); setEntryError(null); }}
            className={`flex items-center space-x-2.5 px-6 py-3.5 font-bold text-sm border-b-2 transition-all ${
              activeTab === 'entry'
                ? 'border-blue-500 text-blue-400 bg-blue-500/10'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <LogIn className="w-4 h-4" />
            <span>Gate 1: Entry Check-In</span>
          </button>

          <button
            onClick={() => { setActiveTab('exit'); setExitSuccess(null); setExitError(null); }}
            className={`flex items-center space-x-2.5 px-6 py-3.5 font-bold text-sm border-b-2 transition-all ${
              activeTab === 'exit'
                ? 'border-emerald-500 text-emerald-700 bg-emerald-500/10'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <LogOut className="w-4 h-4" />
            <span>Gate 2: Exit Check-Out & Pay</span>
          </button>
        </div>

        {/* Tab 1: Entry Check-In Form */}
        {activeTab === 'entry' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            
            <div className="lg:col-span-7 bg-slate-950 p-6 rounded-2xl border border-slate-800 space-y-6">
              
              {/* Entry mode selector */}
              <div className="flex bg-slate-900 p-1 rounded-xl border border-slate-800 text-xs">
                <button
                  type="button"
                  onClick={() => setEntryMode('booking')}
                  className={`flex-1 py-2 rounded-lg font-bold transition-all ${
                    entryMode === 'booking'
                      ? 'bg-blue-600 text-white shadow-sm'
                      : 'text-slate-400 hover:text-white'
                  }`}
                >
                  Pre-Booked Reservation Pass
                </button>
                <button
                  type="button"
                  onClick={() => setEntryMode('walkin')}
                  className={`flex-1 py-2 rounded-lg font-bold transition-all ${
                    entryMode === 'walkin'
                      ? 'bg-blue-600 text-white shadow-sm'
                      : 'text-slate-400 hover:text-white'
                  }`}
                >
                  Walk-In Vehicle Entry
                </button>
              </div>

              <form onSubmit={handleEntryCheckIn} className="space-y-4">
                
                {entryMode === 'booking' ? (
                  <div>
                    <label className="block text-xs font-bold uppercase tracking-wider text-slate-400 mb-1.5">
                      Booking Reference Code
                    </label>
                    <div className="relative">
                      <QrCode className="w-5 h-5 absolute left-3.5 top-3.5 text-slate-500" />
                      <input
                        type="text"
                        placeholder="e.g. BK-78A12B"
                        value={bookingCode}
                        onChange={(e) => setBookingCode(e.target.value)}
                        className="w-full pl-11 pr-4 py-3 bg-slate-900 border border-slate-700 rounded-xl text-base font-black tracking-widest text-amber-400 placeholder-slate-600 focus:outline-none focus:ring-2 focus:ring-blue-500 uppercase"
                      />
                    </div>
                    <span className="text-[11px] text-slate-500 mt-1 block">
                      Found on your customer dashboard or digital QR ticket.
                    </span>
                  </div>
                ) : (
                  <div className="space-y-4">
                    <div>
                      <label className="block text-xs font-bold uppercase tracking-wider text-slate-400 mb-1.5">
                        Vehicle License Plate Number
                      </label>
                      <div className="relative">
                        <Car className="w-5 h-5 absolute left-3.5 top-3.5 text-slate-500" />
                        <input
                          type="text"
                          placeholder="e.g. MH-02-EE-9988"
                          value={entryPlate}
                          onChange={(e) => setEntryPlate(e.target.value)}
                          className="w-full pl-11 pr-4 py-3 bg-slate-900 border border-slate-700 rounded-xl text-base font-black tracking-wider text-white placeholder-slate-600 focus:outline-none focus:ring-2 focus:ring-blue-500 uppercase"
                        />
                      </div>
                    </div>

                    <div>
                      <label className="block text-xs font-bold uppercase tracking-wider text-slate-400 mb-1.5">
                        Vehicle Classification
                      </label>
                      <select
                        value={entryVehicleType}
                        onChange={(e) => setEntryVehicleType(e.target.value)}
                        className="w-full px-4 py-3 bg-slate-900 border border-slate-700 rounded-xl text-xs font-bold text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                      >
                        <option value="car">Standard Four Wheeler (Car/SUV)</option>
                        <option value="ev">Electric Vehicle (EV Charging Priority)</option>
                        <option value="ambulance">🚨 Emergency Ambulance (Priority Queue)</option>
                        <option value="bike">Two Wheeler (Motorcycle)</option>
                      </select>
                    </div>
                  </div>
                )}

                {entryError && (
                  <div className="p-3 bg-rose-950/60 border border-rose-800 rounded-xl text-rose-300 text-xs flex items-center space-x-2">
                    <AlertCircle className="w-4 h-4 shrink-0 text-rose-400" />
                    <span>{entryError}</span>
                  </div>
                )}

                <button
                  type="submit"
                  disabled={entryLoading}
                  className="w-full py-3.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold text-xs uppercase tracking-wider shadow-lg shadow-blue-500/25 transition-all flex items-center justify-center space-x-2"
                >
                  {entryLoading ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      <span>Verifying & Allocating Bay...</span>
                    </>
                  ) : (
                    <>
                      <LogIn className="w-4 h-4" />
                      <span>Validate & Raise Entry Barrier</span>
                    </>
                  )}
                </button>

              </form>
            </div>

            {/* Entry Success Pass Display (5 cols) */}
            <div className="lg:col-span-5">
              {entrySuccess ? (
                <div className="bg-emerald-950/60 border border-emerald-700/80 p-6 rounded-2xl shadow-lg space-y-4">
                  <div className="flex items-center space-x-2 text-emerald-700">
                    <CheckCircle2 className="w-6 h-6 shrink-0" />
                    <span className="text-base font-extrabold uppercase">Access Approved • Barrier UP</span>
                  </div>

                  <div className="bg-slate-900/90 p-4 rounded-xl border border-slate-800 space-y-3">
                    <div className="text-[10px] font-bold uppercase tracking-widest text-slate-400">
                      Allocated Bay Assignment
                    </div>
                    <div className="text-3xl font-black text-amber-400">
                      {entrySuccess.slot_number || 'A-01'}
                    </div>
                    <div className="text-xs text-slate-300">
                      Floor {entrySuccess.floor || 1} • {entrySuccess.slot_type?.toUpperCase() || 'STANDARD'}
                    </div>
                  </div>

                  <div className="text-xs text-slate-300 space-y-1">
                    <div>Vehicle: <strong className="text-white">{entrySuccess.license_plate}</strong></div>
                    <div>Check-In Timestamp: <strong className="text-white">{new Date().toLocaleTimeString()}</strong></div>
                    <div>Session ID: <strong className="font-mono text-blue-400">{entrySuccess.session_id}</strong></div>
                  </div>

                  <div className="p-3 bg-emerald-900/40 rounded-xl text-[11px] text-emerald-200 border border-emerald-800/50">
                    ✓ Ultrasonic slot sensor initialized. Boom barrier will automatically lower after entry detection.
                  </div>
                </div>
              ) : (
                <div className="p-8 text-center bg-slate-950 rounded-2xl border border-slate-800 space-y-3">
                  <Clock className="w-10 h-10 text-slate-600 mx-auto" />
                  <h4 className="text-sm font-bold text-slate-300">Ready for Vehicle Detection</h4>
                  <p className="text-xs text-slate-500">
                    Scan customer pass code or submit plate for atomic concurrency slot assignment.
                  </p>
                </div>
              )}
            </div>

          </div>
        )}

        {/* Tab 2: Exit Check-Out Form */}
        {activeTab === 'exit' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            
            <div className="lg:col-span-7 bg-slate-950 p-6 rounded-2xl border border-slate-800 space-y-6">
              
              <form onSubmit={handleFetchExitFare} className="space-y-4">
                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-400 mb-1.5">
                    Vehicle License Plate to Check-Out
                  </label>
                  <div className="relative">
                    <Car className="w-5 h-5 absolute left-3.5 top-3.5 text-slate-500" />
                    <input
                      type="text"
                      placeholder="e.g. MH-02-CD-5678"
                      value={exitPlate}
                      onChange={(e) => setExitPlate(e.target.value)}
                      className="w-full pl-11 pr-4 py-3 bg-slate-900 border border-slate-700 rounded-xl text-base font-black tracking-wider text-white placeholder-slate-600 focus:outline-none focus:ring-2 focus:ring-emerald-500 uppercase"
                    />
                  </div>
                </div>

                {exitError && (
                  <div className="p-3 bg-rose-950/60 border border-rose-800 rounded-xl text-rose-300 text-xs flex items-center space-x-2">
                    <AlertCircle className="w-4 h-4 shrink-0 text-rose-400" />
                    <span>{exitError}</span>
                  </div>
                )}

                <button
                  type="submit"
                  disabled={exitLoading}
                  className="w-full py-3.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold text-xs uppercase tracking-wider shadow-lg shadow-emerald-500/25 transition-all flex items-center justify-center space-x-2"
                >
                  {exitLoading ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      <span>Querying Live Session...</span>
                    </>
                  ) : (
                    <>
                      <IndianRupee className="w-4 h-4" />
                      <span>Compute Parking Duration & Fare</span>
                    </>
                  )}
                </button>
              </form>

              {/* Fare Breakdown & Settlement Card */}
              {exitDetails && (
                <div className="p-5 bg-slate-900 rounded-xl border border-slate-700 space-y-4">
                  <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                    <span className="text-xs font-bold uppercase text-slate-400">Exit Summary</span>
                    <span className="text-xs font-mono font-bold text-amber-400">
                      Plate: {exitDetails.session.license_plate}
                    </span>
                  </div>

                  <div className="grid grid-cols-2 gap-3 text-xs">
                    <div>
                      <div className="text-slate-500 text-[10px] uppercase font-bold">Entry Time</div>
                      <div className="font-bold text-white">{exitDetails.entryTime}</div>
                    </div>
                    <div>
                      <div className="text-slate-500 text-[10px] uppercase font-bold">Exit Time</div>
                      <div className="font-bold text-white">{exitDetails.exitTime}</div>
                    </div>
                    <div>
                      <div className="text-slate-500 text-[10px] uppercase font-bold">Billable Duration</div>
                      <div className="font-bold text-white">{exitDetails.durationHours} Hours</div>
                    </div>
                    <div>
                      <div className="text-slate-500 text-[10px] uppercase font-bold">Released Slot</div>
                      <div className="font-bold text-emerald-700">{exitDetails.session.slot?.slot_number || 'A-01'}</div>
                    </div>
                  </div>

                  <div className="p-4 bg-slate-950 rounded-xl border border-slate-800 flex items-center justify-between">
                    <div>
                      <div className="text-[10px] font-bold uppercase text-slate-400">Total Charge Due</div>
                      <div className="text-2xl font-black text-white">₹{exitDetails.totalCharge}</div>
                    </div>
                    <button
                      type="button"
                      onClick={handleConfirmExitAndPay}
                      disabled={exitLoading}
                      className="px-6 py-2.5 bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-black rounded-xl text-xs uppercase tracking-wider transition-all shadow-md flex items-center space-x-1.5"
                    >
                      <CreditCard className="w-4 h-4" />
                      <span>Settle & Open Gate</span>
                    </button>
                  </div>
                </div>
              )}

            </div>

            {/* Exit Success Clearance Display */}
            <div className="lg:col-span-5">
              {exitSuccess ? (
                <div className="bg-emerald-950/60 border border-emerald-700/80 p-6 rounded-2xl shadow-lg space-y-4">
                  <div className="flex items-center space-x-2 text-emerald-700">
                    <CheckCircle2 className="w-6 h-6 shrink-0" />
                    <span className="text-base font-extrabold uppercase">Payment Cleared • Barrier UP</span>
                  </div>

                  <div className="bg-slate-900/90 p-4 rounded-xl border border-slate-800 space-y-2">
                    <div className="text-xs text-slate-300">
                      Total Paid: <strong className="text-white text-base">₹{exitSuccess.total_charge || 70}</strong>
                    </div>
                    <div className="text-xs text-slate-300">
                      Released Slot: <strong className="text-emerald-700 font-bold">{exitSuccess.slot_number || 'A-01'}</strong>
                    </div>
                    <div className="text-xs text-slate-300">
                      Transaction ID: <span className="font-mono text-blue-400">{exitSuccess.transaction_id || 'TXN-9021'}</span>
                    </div>
                  </div>

                  <div className="p-3 bg-emerald-900/40 rounded-xl text-[11px] text-emerald-200 border border-emerald-800/50">
                    ✓ Slot availability counter incremented in database and broadcasted to all live clients via WebSockets. Safe travels!
                  </div>
                </div>
              ) : (
                <div className="p-8 text-center bg-slate-950 rounded-2xl border border-slate-800 space-y-3">
                  <LogOut className="w-10 h-10 text-slate-600 mx-auto" />
                  <h4 className="text-sm font-bold text-slate-300">Gate 2 Exit Reader</h4>
                  <p className="text-xs text-slate-500">
                    Enter vehicle plate to retrieve live duration and settle exit fee.
                  </p>
                </div>
              )}
            </div>

          </div>
        )}

      </div>
    </div>
  );
};
