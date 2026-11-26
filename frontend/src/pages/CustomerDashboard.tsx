import React, { useState, useEffect } from 'react';
import { 
  Car, QrCode, Clock, Calendar, CheckCircle2, 
  XCircle, AlertCircle, Plus, IndianRupee, MapPin, 
  ChevronRight, ArrowRight, ShieldCheck, Download, Bell, Zap, ExternalLink 
} from 'lucide-react';
import { api } from '../api/client';
import { Reservation, ParkingSession, Vehicle, Notification } from '../types';
import { useAuth } from '../context/AuthContext';

interface CustomerDashboardProps {
  onNavigateToFind: () => void;
  onNavigateToGate: () => void;
}

export const CustomerDashboard: React.FC<CustomerDashboardProps> = ({
  onNavigateToFind,
  onNavigateToGate,
}) => {
  const { user } = useAuth();
  const [reservations, setReservations] = useState<Reservation[]>([]);
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [loading, setLoading] = useState(true);

  // New vehicle form state
  const [showAddVehicle, setShowAddVehicle] = useState(false);
  const [newPlate, setNewPlate] = useState('');
  const [newModel, setNewModel] = useState('');
  const [newColor, setNewColor] = useState('');
  const [newType, setNewType] = useState('car');
  const [addingVehicle, setAddingVehicle] = useState(false);

  // Active parking elapsed seconds
  const [elapsedSeconds, setElapsedSeconds] = useState(1420); // simulated live timer

  useEffect(() => {
    loadDashboardData();
    const interval = setInterval(() => {
      setElapsedSeconds((prev) => prev + 1);
    }, 1000);
    return () => clearInterval(interval);
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      const [resData, vehData, notifData] = await Promise.all([
        api.getMyReservations().catch(() => []),
        api.getVehicles().catch(() => []),
        api.getNotifications().catch(() => []),
      ]);
      setReservations(resData);
      setVehicles(vehData);
      setNotifications(notifData);
    } catch (err) {
      console.error('Failed to load dashboard data:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleAddVehicle = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newPlate.trim()) return;
    setAddingVehicle(true);
    try {
      const added = await api.addVehicle({
        license_plate: newPlate.trim().toUpperCase(),
        vehicle_type: newType,
        model_name: newModel.trim() || undefined,
        color: newColor.trim() || undefined,
      });
      setVehicles([...vehicles, added]);
      setNewPlate('');
      setNewModel('');
      setNewColor('');
      setShowAddVehicle(false);
    } catch (err) {
      console.error('Failed to add vehicle:', err);
    } finally {
      setAddingVehicle(false);
    }
  };

  const handleCancelReservation = async (reservationId: number) => {
    if (!window.confirm('Are you sure you want to cancel this reservation? Full refund will be initiated.')) {
      return;
    }
    try {
      await api.cancelReservation(reservationId);
      loadDashboardData();
    } catch (err) {
      alert('Unable to cancel reservation.');
    }
  };

  // Find active or upcoming booking
  const activeReservation = reservations.find((r) => r.status === 'confirmed' || r.status === 'active');

  // Format timer
  const formatTimer = (secs: number) => {
    const h = Math.floor(secs / 3600);
    const m = Math.floor((secs % 3600) / 60);
    const s = secs % 60;
    return `${h.toString().padStart(2, '0')}:${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
  };

  return (
    <div className="min-h-screen bg-slate-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
        
        {/* User Profile Banner */}
        <div className="bg-white rounded-2xl border border-slate-200/90 p-6 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-center space-x-4">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-tr from-blue-600 to-indigo-600 flex items-center justify-center text-white text-xl font-black shadow-md shadow-blue-500/20">
              {user?.full_name ? user.full_name[0] : 'U'}
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h1 className="text-xl sm:text-2xl font-black text-slate-900 tracking-tight">
                  {user?.full_name || 'Rahul Sharma'}
                </h1>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase bg-emerald-50 text-emerald-700 border border-emerald-200">
                  Verified Member
                </span>
              </div>
              <p className="text-xs text-slate-500 mt-0.5">
                {user?.email} • {vehicles.length} Registered Vehicles • Auto-Pay Active
              </p>
            </div>
          </div>

          {/* Quick CTA Actions */}
          <div className="flex flex-wrap items-center gap-2.5">
            <button
              onClick={onNavigateToFind}
              className="px-4 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-bold transition-all shadow-sm flex items-center space-x-2"
            >
              <Car className="w-4 h-4" />
              <span>Book Parking Bay</span>
            </button>
            <button
              onClick={onNavigateToGate}
              className="px-4 py-2.5 bg-slate-900 hover:bg-slate-800 text-white rounded-xl text-xs font-bold transition-all shadow-sm flex items-center space-x-2"
            >
              <QrCode className="w-4 h-4" />
              <span>Gate Self-Service Check-In</span>
            </button>
          </div>
        </div>

        {/* Digital Parking Pass & Active Session Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          
          {/* Digital Parking Pass (SpotHero / Park+ Card) - 7 cols */}
          <div className="lg:col-span-7">
            <div className="bg-white rounded-2xl border border-slate-200/90 shadow-sm overflow-hidden h-full flex flex-col justify-between">
              
              <div className="p-6">
                <div className="flex items-center justify-between border-b border-slate-100 pb-4 mb-4">
                  <div>
                    <span className="text-[10px] font-extrabold uppercase tracking-wider text-blue-600">
                      Digital Parking Pass
                    </span>
                    <h3 className="text-lg font-bold text-slate-900">
                      {activeReservation ? 'Active / Upcoming Reservation' : 'No Active Booking'}
                    </h3>
                  </div>
                  {activeReservation && (
                    <span className="px-3 py-1 rounded-full text-xs font-extrabold uppercase tracking-wide bg-emerald-100 text-emerald-800 flex items-center space-x-1">
                      <span className="w-2 h-2 rounded-full bg-emerald-700 animate-pulse"></span>
                      <span>{activeReservation.status}</span>
                    </span>
                  )}
                </div>

                {activeReservation ? (
                  <div className="space-y-6">
                    {/* Pass Barcode / QR Simulation */}
                    <div className="bg-gradient-to-r from-slate-900 to-slate-800 text-white p-5 rounded-2xl shadow-inner flex flex-col sm:flex-row items-center justify-between gap-6">
                      <div className="space-y-3">
                        <div>
                          <div className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">
                            Booking Reference ID
                          </div>
                          <div className="text-2xl font-black text-amber-400 tracking-wider">
                            {activeReservation.booking_code}
                          </div>
                        </div>

                        <div className="grid grid-cols-2 gap-4 text-xs">
                          <div>
                            <div className="text-slate-400 text-[10px] uppercase font-semibold">Bay Allocated</div>
                            <div className="font-extrabold text-white text-base">
                              {activeReservation.slot?.slot_number || 'A-01'}
                            </div>
                          </div>
                          <div>
                            <div className="text-slate-400 text-[10px] uppercase font-semibold">Vehicle Plate</div>
                            <div className="font-extrabold text-white text-base">
                              {activeReservation.license_plate}
                            </div>
                          </div>
                        </div>
                      </div>

                      {/* Styled Simulated QR Code */}
                      <div className="bg-white p-3 rounded-xl shadow-md shrink-0 flex flex-col items-center">
                        <div className="w-24 h-24 bg-slate-950 p-1.5 rounded-lg grid grid-cols-5 gap-0.5">
                          {Array.from({ length: 25 }).map((_, i) => (
                            <div
                              key={i}
                              className={`rounded-[1px] ${
                                [0, 1, 3, 4, 5, 9, 10, 12, 14, 15, 19, 20, 21, 23, 24].includes(i)
                                  ? 'bg-white'
                                  : 'bg-transparent'
                              }`}
                            ></div>
                          ))}
                        </div>
                        <span className="text-[9px] font-bold text-slate-600 uppercase mt-1 tracking-wider">
                          Scan At Barrier
                        </span>
                      </div>
                    </div>

                    {/* Facility and Schedule Details */}
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
                      <div className="p-3 bg-slate-50 rounded-xl border border-slate-100 space-y-1">
                        <div className="text-slate-400 text-[10px] font-bold uppercase">Parking Facility</div>
                        <div className="font-bold text-slate-900 text-sm">
                          {activeReservation.slot?.facility?.name || 'ParkFlow BKC Tech Express'}
                        </div>
                        <div className="text-slate-500 flex items-center">
                          <MapPin className="w-3.5 h-3.5 mr-1 text-slate-400" />
                          {activeReservation.slot?.facility?.address || 'Bandra Kurla Complex, Mumbai'}
                        </div>
                      </div>

                      <div className="p-3 bg-slate-50 rounded-xl border border-slate-100 space-y-1">
                        <div className="text-slate-400 text-[10px] font-bold uppercase">Time Window</div>
                        <div className="font-bold text-slate-900 text-sm">
                          {activeReservation.duration_hours} Hours Reserved
                        </div>
                        <div className="text-slate-500 flex items-center">
                          <Clock className="w-3.5 h-3.5 mr-1 text-slate-400" />
                          Starts: {new Date(activeReservation.start_time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </div>
                      </div>
                    </div>

                    {/* Action Buttons for Active Pass */}
                    <div className="flex flex-wrap items-center gap-3 pt-2">
                      <button
                        onClick={onNavigateToGate}
                        className="px-4 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-bold transition-all shadow-sm flex items-center space-x-1.5"
                      >
                        <QrCode className="w-4 h-4" />
                        <span>Present QR at Entry Gate 1</span>
                      </button>

                      <button
                        onClick={() => handleCancelReservation(activeReservation.id)}
                        className="px-4 py-2.5 bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200 rounded-xl text-xs font-bold transition-all flex items-center space-x-1.5"
                      >
                        <XCircle className="w-4 h-4" />
                        <span>Cancel Booking</span>
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="text-center py-12 space-y-4">
                    <div className="w-16 h-16 rounded-2xl bg-blue-50 text-blue-600 flex items-center justify-center mx-auto">
                      <Car className="w-8 h-8" />
                    </div>
                    <div>
                      <h4 className="text-base font-bold text-slate-900">Ready to park hassle-free?</h4>
                      <p className="text-xs text-slate-500 max-w-sm mx-auto mt-1">
                        Pre-book a guaranteed parking bay at BKC, Indiranagar, CP, or CyberHub with atomic lock protection.
                      </p>
                    </div>
                    <button
                      onClick={onNavigateToFind}
                      className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-bold transition-all shadow-sm shadow-blue-500/20"
                    >
                      Find Nearest Available Bay
                    </button>
                  </div>
                )}
              </div>

              {/* Pass Footer Safeguard Note */}
              <div className="px-6 py-3 bg-slate-50 border-t border-slate-100 text-[11px] text-slate-500 flex items-center justify-between">
                <span className="flex items-center">
                  <ShieldCheck className="w-3.5 h-3.5 mr-1.5 text-emerald-600" />
                  Protected by Bank-Grade Concurrency Mutex
                </span>
                <span className="font-semibold text-slate-700">Digital Pass Valid</span>
              </div>

            </div>
          </div>

          {/* Active Live Session Monitor + Vehicles (5 cols) */}
          <div className="lg:col-span-5 space-y-8">
            
            {/* Live Session Counter */}
            <div className="bg-gradient-to-br from-blue-900 to-indigo-950 text-white rounded-2xl p-6 shadow-md relative overflow-hidden">
              <div className="absolute top-0 right-0 w-36 h-36 bg-blue-500/10 rounded-full blur-2xl"></div>
              
              <div className="relative z-10 space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-extrabold uppercase tracking-widest text-blue-300 flex items-center space-x-1.5">
                    <span className="w-2 h-2 rounded-full bg-emerald-700 animate-ping"></span>
                    <span>Live Gate Telemetry</span>
                  </span>
                  <span className="text-xs bg-white/10 px-2 py-0.5 rounded text-slate-200">
                    Sensor: US-001 (ACTIVE)
                  </span>
                </div>

                <div>
                  <div className="text-xs text-slate-300">Elapsed Parking Time:</div>
                  <div className="text-3xl font-black font-mono tracking-wider text-white mt-1">
                    {formatTimer(elapsedSeconds)}
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3 pt-2 border-t border-white/10 text-xs">
                  <div>
                    <div className="text-slate-400 text-[10px] uppercase font-semibold">Accrued Charge</div>
                    <div className="text-lg font-black text-amber-400">₹70.00</div>
                  </div>
                  <div>
                    <div className="text-slate-400 text-[10px] uppercase font-semibold">Active Bay</div>
                    <div className="text-lg font-black text-white">Bay A-01</div>
                  </div>
                </div>

                <button
                  onClick={onNavigateToGate}
                  className="w-full py-2.5 bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-bold rounded-xl text-xs transition-all shadow-md flex items-center justify-center space-x-2"
                >
                  <ArrowRight className="w-4 h-4" />
                  <span>Exit Gate & Settle Payment</span>
                </button>
              </div>
            </div>

            {/* My Vehicles Card */}
            <div className="bg-white rounded-2xl border border-slate-200/90 shadow-sm p-6 space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-base font-bold text-slate-900">Registered Vehicles</h3>
                  <p className="text-xs text-slate-500">Fast check-in enabled for registered plates</p>
                </div>
                <button
                  onClick={() => setShowAddVehicle(!showAddVehicle)}
                  className="px-3 py-1.5 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg text-xs font-bold transition-colors flex items-center space-x-1"
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span>Add Vehicle</span>
                </button>
              </div>

              {/* Add Vehicle Inline Form */}
              {showAddVehicle && (
                <form onSubmit={handleAddVehicle} className="p-4 bg-slate-50 rounded-xl border border-slate-200 space-y-3">
                  <div className="text-xs font-bold text-slate-700">Add New Vehicle</div>
                  <div className="grid grid-cols-2 gap-2">
                    <input
                      type="text"
                      placeholder="Plate (e.g. MH-02-CD-5678)"
                      value={newPlate}
                      onChange={(e) => setNewPlate(e.target.value)}
                      className="px-3 py-2 bg-white border border-slate-200 rounded-lg text-xs font-bold uppercase focus:outline-none focus:ring-1 focus:ring-blue-500"
                      required
                    />
                    <input
                      type="text"
                      placeholder="Model (e.g. Tesla Model 3)"
                      value={newModel}
                      onChange={(e) => setNewModel(e.target.value)}
                      className="px-3 py-2 bg-white border border-slate-200 rounded-lg text-xs focus:outline-none focus:ring-1 focus:ring-blue-500"
                    />
                  </div>
                  <div className="flex items-center justify-between">
                    <select
                      value={newType}
                      onChange={(e) => setNewType(e.target.value)}
                      className="px-2.5 py-1.5 bg-white border border-slate-200 rounded-lg text-xs font-semibold focus:outline-none"
                    >
                      <option value="car">Car (Sedan/SUV)</option>
                      <option value="ev">Electric Vehicle (EV)</option>
                      <option value="bike">Motorcycle / Scooter</option>
                    </select>
                    <div className="space-x-2">
                      <button
                        type="button"
                        onClick={() => setShowAddVehicle(false)}
                        className="px-3 py-1.5 text-xs text-slate-600 hover:bg-slate-200 rounded-lg"
                      >
                        Cancel
                      </button>
                      <button
                        type="submit"
                        disabled={addingVehicle}
                        className="px-3 py-1.5 bg-blue-600 text-white rounded-lg text-xs font-bold hover:bg-blue-700"
                      >
                        {addingVehicle ? 'Saving...' : 'Save Plate'}
                      </button>
                    </div>
                  </div>
                </form>
              )}

              {/* Vehicle List */}
              <div className="space-y-2.5">
                {vehicles.length === 0 ? (
                  <p className="text-xs text-slate-400 py-3 text-center">No vehicles registered yet.</p>
                ) : (
                  vehicles.map((v) => (
                    <div
                      key={v.id}
                      className="p-3 bg-slate-50/80 rounded-xl border border-slate-100 flex items-center justify-between"
                    >
                      <div className="flex items-center space-x-3">
                        <div className="w-9 h-9 rounded-lg bg-blue-100 text-blue-700 flex items-center justify-center shrink-0">
                          <Car className="w-5 h-5" />
                        </div>
                        <div>
                          <div className="text-xs font-black text-slate-900 tracking-wider">
                            {v.license_plate}
                          </div>
                          <div className="text-[11px] text-slate-500">
                            {v.model_name || 'Vehicle'} • {v.vehicle_type.toUpperCase()}
                          </div>
                        </div>
                      </div>
                      <span className="text-[10px] font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-100">
                        FastTag Ready
                      </span>
                    </div>
                  ))
                )}
              </div>
            </div>

          </div>

        </div>

        {/* Booking History Table */}
        <div className="bg-white rounded-2xl border border-slate-200/90 shadow-sm overflow-hidden">
          <div className="p-6 border-b border-slate-100 flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-slate-900">Booking & Transaction History</h3>
              <p className="text-xs text-slate-500">All past reservations with payment receipts and duration logs</p>
            </div>
            <span className="text-xs font-bold text-slate-400">
              {reservations.length} Total Records
            </span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-500 uppercase tracking-wider text-[10px] font-bold">
                <tr>
                  <th className="py-3 px-6">Booking Ref</th>
                  <th className="py-3 px-6">Facility & Bay</th>
                  <th className="py-3 px-6">Plate</th>
                  <th className="py-3 px-6">Time & Duration</th>
                  <th className="py-3 px-6">Total Amount</th>
                  <th className="py-3 px-6">Status</th>
                  <th className="py-3 px-6 text-right">Receipt</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {reservations.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="py-8 text-center text-slate-400">
                      No past booking history found.
                    </td>
                  </tr>
                ) : (
                  reservations.map((res) => (
                    <tr key={res.id} className="hover:bg-slate-50/60 transition-colors">
                      <td className="py-4 px-6 font-mono font-bold text-slate-900">
                        {res.booking_code}
                      </td>
                      <td className="py-4 px-6">
                        <div className="font-bold text-slate-800">
                          {res.slot?.facility?.name || 'ParkFlow Tech Hub'}
                        </div>
                        <div className="text-[11px] text-slate-400">
                          Bay {res.slot?.slot_number} (Floor {res.slot?.floor || 1})
                        </div>
                      </td>
                      <td className="py-4 px-6 font-bold tracking-wider">
                        {res.license_plate}
                      </td>
                      <td className="py-4 px-6">
                        <div>{new Date(res.start_time).toLocaleDateString()}</div>
                        <div className="text-[11px] text-slate-400">{res.duration_hours} Hours</div>
                      </td>
                      <td className="py-4 px-6 font-bold text-slate-900">
                        ₹{res.total_price}
                      </td>
                      <td className="py-4 px-6">
                        <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase ${
                          res.status === 'confirmed' || res.status === 'active'
                            ? 'bg-emerald-100 text-emerald-800'
                            : res.status === 'completed'
                            ? 'bg-blue-100 text-blue-800'
                            : 'bg-slate-100 text-slate-600'
                        }`}>
                          {res.status}
                        </span>
                      </td>
                      <td className="py-4 px-6 text-right">
                        <button
                          onClick={() => alert(`Tax Invoice for ${res.booking_code}\nAmount: ₹${res.total_price}\nStatus: Settled via Razorpay Simulated`)}
                          className="text-blue-600 hover:text-blue-800 font-semibold inline-flex items-center space-x-1"
                        >
                          <Download className="w-3.5 h-3.5" />
                          <span>PDF</span>
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

      </div>
    </div>
  );
};
