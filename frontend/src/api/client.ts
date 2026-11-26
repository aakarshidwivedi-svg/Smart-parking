import { Facility, Slot, Reservation, ParkingSession, Vehicle, Sensor, AppNotification } from '../types';

const API_BASE = 'http://localhost:8000';

function getAuthHeader(): Record<string, string> {
  const token = localStorage.getItem('parkflow_token');
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export async function apiRequest<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const headers = {
    'Content-Type': 'application/json',
    ...getAuthHeader(),
    ...(options.headers || {})
  };

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ detail: 'Request failed' }));
    const err: any = new Error(errorData.detail || errorData.message || `Error ${response.status}`);
    err.response = { data: errorData, status: response.status };
    throw err;
  }

  return response.json();
}

function normalizeFacility(f: any): Facility {
  return {
    ...f,
    base_hourly_rate: f.hourly_rate ?? 50,
    hourly_rate: f.hourly_rate ?? 50,
    daily_max_rate: f.max_daily_rate ?? 350,
    max_daily_rate: f.max_daily_rate ?? 350,
    operating_hours: f.opening_hours ?? '24/7 Mon-Sun',
    opening_hours: f.opening_hours ?? '24/7 Mon-Sun',
    distance_km: f.distance_km ?? 1.4,
    peak_multiplier: f.peak_multiplier ?? 1.0,
    has_ev_charging: f.has_ev_charging ?? (f.amenities?.some((a: string) => a.toLowerCase().includes('ev')) || false),
    slots: (f.slots || []).map((s: any) => ({
      ...s,
      hourly_rate: s.hourly_rate ?? f.hourly_rate ?? 50,
    })),
  };
}

function normalizeReservation(r: any): Reservation {
  return {
    ...r,
    license_plate: r.vehicle_reg ?? r.license_plate ?? 'MH-02-CD-5678',
    vehicle_reg: r.vehicle_reg ?? r.license_plate ?? 'MH-02-CD-5678',
    total_price: r.total_amount ?? r.total_price ?? 0,
    total_amount: r.total_amount ?? r.total_price ?? 0,
    slot: r.slot ? {
      ...r.slot,
      hourly_rate: r.slot.hourly_rate ?? 50,
    } : undefined,
  };
}

function normalizeSession(s: any): ParkingSession {
  return {
    ...s,
    license_plate: s.vehicle_reg ?? s.license_plate ?? '',
    vehicle_reg: s.vehicle_reg ?? s.license_plate ?? '',
    slot: s.slot ? {
      ...s.slot,
      hourly_rate: s.slot.hourly_rate ?? 50,
    } : undefined,
  };
}

function normalizeVehicle(v: any): Vehicle {
  return {
    ...v,
    license_plate: v.registration_number ?? v.license_plate ?? '',
    registration_number: v.registration_number ?? v.license_plate ?? '',
    model_name: v.make_model ?? v.model_name ?? '',
  };
}

export const api = {
  // Auth
  login: async (emailOrData: any, pass?: string) => {
    const payload = typeof emailOrData === 'string' ? { email: emailOrData, password: pass } : emailOrData;
    return apiRequest<any>('/api/auth/login', { method: 'POST', body: JSON.stringify(payload) });
  },
  register: async (data: any) => {
    return apiRequest<any>('/api/auth/register', { method: 'POST', body: JSON.stringify(data) });
  },
  getMe: () => apiRequest<any>('/api/auth/me'),
  getVehicles: async () => {
    const list = await apiRequest<any[]>('/api/auth/vehicles');
    return list.map(normalizeVehicle);
  },
  addVehicle: async (data: any) => {
    const payload = {
      registration_number: data.license_plate || data.registration_number,
      vehicle_type: data.vehicle_type || 'Sedan',
      make_model: data.model_name || data.make_model,
      is_default: data.is_default || false,
    };
    const res = await apiRequest<any>('/api/auth/vehicles', { method: 'POST', body: JSON.stringify(payload) });
    return normalizeVehicle(res);
  },

  // Facilities
  getFacilities: async (params: { city?: string; query?: string; search?: string; ev_only?: boolean; max_price?: number } = {}) => {
    const q = new URLSearchParams();
    if (params.city) q.set('city', params.city);
    const searchQuery = params.search || params.query;
    if (searchQuery) q.set('query', searchQuery);
    if (params.ev_only) q.set('ev_only', 'true');
    if (params.max_price) q.set('max_price', params.max_price.toString());
    const data = await apiRequest<any[]>(`/api/facilities?${q.toString()}`);
    return data.map(normalizeFacility);
  },
  getFacility: async (id: number) => {
    const f = await apiRequest<any>(`/api/facilities/${id}`);
    return normalizeFacility(f);
  },

  // Bookings / Reservations
  createReservation: async (data: any) => {
    const payload = {
      facility_id: data.facility_id || 1,
      slot_id: data.slot_id,
      vehicle_reg: data.license_plate || data.vehicle_reg,
      duration_hours: data.duration_hours || 2.0,
      start_time: data.start_time,
    };
    const res = await apiRequest<any>('/api/bookings', { method: 'POST', body: JSON.stringify(payload) });
    return normalizeReservation(res);
  },
  createBooking: async (data: any) => {
    return api.createReservation(data);
  },
  getMyReservations: async () => {
    const list = await apiRequest<any[]>('/api/bookings/my');
    return list.map(normalizeReservation);
  },
  getMyBookings: async () => {
    return api.getMyReservations();
  },
  cancelReservation: (id: number) => apiRequest<any>(`/api/bookings/${id}/cancel`, { method: 'POST' }),
  cancelBooking: (id: number) => apiRequest<any>(`/api/bookings/${id}/cancel`, { method: 'POST' }),

  // Sessions / Gate
  checkIn: async (data: any) => {
    const payload = {
      booking_code: data.booking_code,
      vehicle_reg: data.license_plate || data.vehicle_reg || 'MH-02-CD-5678',
      facility_id: data.facility_id || 1,
      gate: data.gate || 'Entry A',
      is_emergency: data.is_emergency || data.vehicle_type === 'ambulance' || false,
    };
    return apiRequest<any>('/api/sessions/check-in', { method: 'POST', body: JSON.stringify(payload) });
  },
  checkOut: async (idOrData: any) => {
    let payload;
    if (typeof idOrData === 'object') {
      payload = {
        vehicle_reg: idOrData.license_plate || idOrData.vehicle_reg,
        facility_id: idOrData.facility_id || 1,
        gate: idOrData.gate || 'Exit A',
      };
    } else {
      // Find session to get vehicle_reg & facility_id
      const sessions = await api.getActiveSessions();
      const sess = sessions.find((s) => s.id === idOrData);
      payload = {
        vehicle_reg: sess?.vehicle_reg || 'MH-02-CD-5678',
        facility_id: sess?.facility_id || 1,
        gate: 'Exit A',
      };
    }
    return apiRequest<any>('/api/sessions/check-out', { method: 'POST', body: JSON.stringify(payload) });
  },
  getActiveSessions: async (facilityId?: number) => {
    const list = await apiRequest<any[]>(`/api/sessions/active${facilityId ? `?facility_id=${facilityId}` : ''}`);
    return list.map(normalizeSession);
  },

  // Payments
  checkoutPayment: (data: any) => apiRequest<any>('/api/payments/checkout', { method: 'POST', body: JSON.stringify(data) }),
  createPayment: (data: any) => apiRequest<any>('/api/payments/checkout', { method: 'POST', body: JSON.stringify(data) }),
  getPaymentHistory: () => apiRequest<any[]>('/api/payments/history'),

  // Sensors & Notifications
  getSensors: (facilityId?: number) => apiRequest<Sensor[]>(`/api/sensors${facilityId ? `?facility_id=${facilityId}` : ''}`),
  getNotifications: () => apiRequest<AppNotification[]>('/api/notifications'),
  markNotificationRead: (id: number) => apiRequest<any>(`/api/notifications/${id}/read`, { method: 'POST' }),

  // Admin
  getAdminMetrics: () => apiRequest<any>('/api/admin/metrics'),
  simulateAdminEvent: (eventType: 'arrival' | 'exit') => apiRequest<any>(`/api/admin/simulate-event?event_type=${eventType}`, { method: 'POST' }),
  addFacility: (data: any) => apiRequest<any>('/api/admin/facilities', { method: 'POST', body: JSON.stringify(data) }),
  addSlot: (facilityId: number, data: any) => apiRequest<any>(`/api/admin/facilities/${facilityId}/slots`, { method: 'POST', body: JSON.stringify(data) }),
  getAllBookings: () => apiRequest<any[]>('/api/admin/bookings'),
  getAllSessions: () => apiRequest<any[]>('/api/admin/sessions'),

  // OS Lab Original Execution
  launchDesktopGui: () => apiRequest<any>('/api/os-lab/launch-desktop-gui', { method: 'POST' }),
  runOriginalScenario: (scenarioId: number) => apiRequest<any>(`/api/os-lab/run-scenario/${scenarioId}`, { method: 'POST' }),
  getBankersDetailedTrace: () => apiRequest<any>('/api/os-lab/bankers-trace'),
  requestBankersOriginal: (data: { fleet: string; request: number[] }) => apiRequest<any>('/api/os-lab/bankers/request-original', { method: 'POST', body: JSON.stringify(data) }),
  getDatasetAnalytics: () => apiRequest<any>('/api/os-lab/dataset-analytics'),
  runOriginalTests: () => apiRequest<any>('/api/os-lab/run-tests', { method: 'POST' }),

  // OS Lab
  getOSStatus: () => apiRequest<any>('/api/os-lab/status'),
  getOsLabStatus: () => apiRequest<any>('/api/os-lab/status'),
  runRaceDemo: (mode: 'unsynchronized' | 'mutex') => apiRequest<any>(`/api/os-lab/race-demo/${mode}`, { method: 'POST' }),
  runRaceConditionDemo: async (options: { slot_id?: number; num_threads?: number; use_mutex: boolean }) => {
    const endpoint = options.use_mutex ? '/api/os-lab/race-demo/mutex' : '/api/os-lab/race-demo/unsynchronized';
    return apiRequest<any>(endpoint, { method: 'POST' });
  },
  getBankersState: () => apiRequest<any>('/api/os-lab/bankers/state'),
  checkBankerRequest: async (data: { process_id: number; request: number[] }) => {
    const fleetNames = ['Fleet_Alpha', 'Fleet_Beta', 'Fleet_Gamma', 'Fleet_Delta', 'Fleet_Epsilon'];
    const fleet = fleetNames[data.process_id % fleetNames.length];
    const res: any = await apiRequest<any>('/api/os-lab/bankers/request', {
      method: 'POST',
      body: JSON.stringify({ fleet, request: data.request }),
    });
    return {
      is_safe: res.granted,
      message: res.message,
      safe_sequence: res.details?.safe_sequence,
    };
  },
  requestBankers: (data: any) => apiRequest<any>('/api/os-lab/bankers/request', { method: 'POST', body: JSON.stringify(data) }),
  resetBankers: () => apiRequest<any>('/api/os-lab/bankers/reset', { method: 'POST' }),
  getRagState: async () => {
    const state: any = await apiRequest<any>('/api/os-lab/deadlock/state');
    return {
      ...state,
      has_cycle: state.status === 'DEADLOCK_DETECTED',
    };
  },
  getDeadlockState: () => apiRequest<any>('/api/os-lab/deadlock/state'),
  triggerDeadlockSim: async (options: { prevent_with_ordering: boolean }) => {
    if (options.prevent_with_ordering) {
      await apiRequest<any>('/api/os-lab/deadlock/prevent', { method: 'POST' });
    } else {
      await apiRequest<any>('/api/os-lab/deadlock/simulate', { method: 'POST' });
    }
    return api.getRagState();
  },
  simulateDeadlock: () => apiRequest<any>('/api/os-lab/deadlock/simulate', { method: 'POST' }),
  preventDeadlock: () => apiRequest<any>('/api/os-lab/deadlock/prevent', { method: 'POST' }),
  resetDeadlock: () => apiRequest<any>('/api/os-lab/deadlock/reset', { method: 'POST' }),
  enqueueEmergency: (reg: string) => apiRequest<any>('/api/os-lab/enqueue-emergency', { method: 'POST', body: JSON.stringify({ vehicle_reg: reg }) }),
};

export function subscribeWebSocket(onMessage: (msg: any) => void): () => void {
  let ws: WebSocket | null = null;
  let isClosed = false;

  try {
    ws = new WebSocket('ws://localhost:8000/ws/live');
    ws.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data);
        onMessage(payload);
      } catch (e) {
        console.error('WS parse error', e);
      }
    };
    ws.onerror = (err) => {
      // Non-fatal if server not yet started
    };
  } catch (err) {
    // Non-fatal
  }

  return () => {
    isClosed = true;
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.close();
    }
  };
}

export const createWebSocket = subscribeWebSocket;
