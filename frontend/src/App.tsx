import React, { useState, useEffect } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { Navbar } from './components/Navbar';
import { Footer } from './components/Footer';
import { LandingPage } from './pages/LandingPage';
import { FindParking } from './pages/FindParking';
import { FacilityDetail } from './pages/FacilityDetail';
import { CustomerDashboard } from './pages/CustomerDashboard';
import { CheckInCheckOut } from './pages/CheckInCheckOut';
import { AdminWorkspace } from './pages/AdminWorkspace';
import { OSLabPage } from './pages/OSLabPage';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';
import { subscribeWebSocket } from './api/client';
import { Bell, Zap, X } from 'lucide-react';

export type Page = 
  | 'landing' 
  | 'find-parking' 
  | 'facility-detail' 
  | 'dashboard' 
  | 'gate' 
  | 'checkin-checkout'
  | 'admin' 
  | 'os-lab' 
  | 'login' 
  | 'register';

interface ToastMessage {
  id: string;
  type: string;
  message: string;
  time: string;
}

const MainApp: React.FC = () => {
  const { isAuthenticated, user } = useAuth();
  const [currentPage, setCurrentPage] = useState<Page>('landing');
  const [selectedFacilityId, setSelectedFacilityId] = useState<number | null>(null);
  const [toasts, setToasts] = useState<ToastMessage[]>([]);

  // Real-time WebSocket event listener
  useEffect(() => {
    const unsubscribe = subscribeWebSocket((data: any) => {
      let toastText = '';
      if (data.type === 'slot_updated') {
        toastText = `Slot ${data.slot_number || ''} status updated to ${data.status} at facility #${data.facility_id}`;
      } else if (data.type === 'gate_event') {
        toastText = `Barrier Event: ${data.event} for vehicle ${data.license_plate || ''}`;
      } else if (data.type === 'reservation_created') {
        toastText = `Atomic Bay Locked: Booking ${data.booking_code || ''} confirmed!`;
      } else if (data.type === 'sensor_ping') {
        // High frequency sensor ping, can be skipped for toast unless significant
        return;
      } else {
        toastText = `Telemetry Broadcast: ${data.message || JSON.stringify(data)}`;
      }

      if (toastText) {
        const newToast: ToastMessage = {
          id: Math.random().toString(36).substring(2, 9),
          type: data.type,
          message: toastText,
          time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
        };
        setToasts((prev) => [newToast, ...prev.slice(0, 3)]);
        setTimeout(() => {
          setToasts((prev) => prev.filter((t) => t.id !== newToast.id));
        }, 5000);
      }
    });

    return () => unsubscribe();
  }, []);

  const handleSelectFacility = (id: number) => {
    setSelectedFacilityId(id);
    setCurrentPage('facility-detail');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleReservationSuccess = (_bookingCode: string) => {
    setCurrentPage('dashboard');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const navigateTo = (page: string) => {
    setCurrentPage(page as Page);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900 font-sans antialiased selection:bg-blue-600 selection:text-white">
      
      {/* Top Main Navigation */}
      <Navbar
        currentPage={currentPage}
        onNavigate={navigateTo}
      />

      {/* Real-time WebSocket Toast Notifications */}
      <div className="fixed bottom-5 right-5 z-50 flex flex-col gap-2 max-w-sm w-full pointer-events-none">
        {toasts.map((toast) => (
          <div
            key={toast.id}
            className="pointer-events-auto bg-slate-900/95 backdrop-blur-md text-white p-3.5 rounded-xl border border-slate-800 shadow-xl flex items-start space-x-3 text-xs animate-in slide-in-from-bottom-5"
          >
            <div className="w-6 h-6 rounded-lg bg-blue-600 flex items-center justify-center shrink-0 mt-0.5">
              <Zap className="w-3.5 h-3.5 text-white" />
            </div>
            <div className="flex-1">
              <div className="flex items-center justify-between text-[10px] text-slate-400 font-mono mb-0.5">
                <span className="uppercase font-bold text-blue-400">Live IoT Broadcast</span>
                <span>{toast.time}</span>
              </div>
              <div className="text-slate-200 leading-snug font-medium">{toast.message}</div>
            </div>
            <button
              onClick={() => setToasts((prev) => prev.filter((t) => t.id !== toast.id))}
              className="text-slate-500 hover:text-white"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          </div>
        ))}
      </div>

      {/* Main Page Content */}
      <main className="flex-1">
        {currentPage === 'landing' && (
          <LandingPage
            onExplore={() => navigateTo('find-parking')}
            onSelectFacility={handleSelectFacility}
            onOpenOsLab={() => navigateTo('os-lab')}
          />
        )}

        {currentPage === 'find-parking' && (
          <FindParking
            onSelectFacility={handleSelectFacility}
          />
        )}

        {currentPage === 'facility-detail' && (
          <FacilityDetail
            facilityId={selectedFacilityId || 1}
            onBack={() => navigateTo('find-parking')}
            onReservationSuccess={handleReservationSuccess}
            onRequireLogin={() => navigateTo('login')}
          />
        )}

        {currentPage === 'dashboard' && (
          <CustomerDashboard
            onNavigateToFind={() => navigateTo('find-parking')}
            onNavigateToGate={() => navigateTo('gate')}
          />
        )}

        {(currentPage === 'gate' || currentPage === 'checkin-checkout') && (
          <CheckInCheckOut />
        )}

        {currentPage === 'admin' && (
          <AdminWorkspace />
        )}

        {currentPage === 'os-lab' && (
          <OSLabPage />
        )}

        {currentPage === 'login' && (
          <LoginPage
            onSuccess={() => navigateTo(user?.role === 'admin' ? 'admin' : 'dashboard')}
            onNavigateToRegister={() => navigateTo('register')}
          />
        )}

        {currentPage === 'register' && (
          <RegisterPage
            onSuccess={() => navigateTo('dashboard')}
            onNavigateToLogin={() => navigateTo('login')}
          />
        )}
      </main>

      {/* Footer (omitted on gate terminal for kiosk view) */}
      {currentPage !== 'gate' && currentPage !== 'checkin-checkout' && (
        <Footer
          onNavigate={(page) => navigateTo(page as Page)}
        />
      )}

    </div>
  );
};

export default function App() {
  return (
    <AuthProvider>
      <MainApp />
    </AuthProvider>
  );
}
