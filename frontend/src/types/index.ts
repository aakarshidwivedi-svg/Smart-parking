export interface User {
  id: number;
  email: string;
  full_name: string;
  role: 'customer' | 'admin';
  phone?: string;
  created_at?: string;
}

export interface Vehicle {
  id: number;
  registration_number: string;
  license_plate: string;
  vehicle_type: string;
  make_model?: string;
  model_name?: string;
  color?: string;
  is_default: boolean;
}

export interface Slot {
  id: number;
  facility_id: number;
  slot_number: string;
  slot_type: 'regular' | 'ev' | 'accessible' | 'vip' | string;
  status: 'available' | 'occupied' | 'reserved' | 'maintenance' | string;
  floor: string;
  sensor_id?: string;
  current_vehicle?: string;
  hourly_rate?: number;
  facility?: Facility;
}

export interface Facility {
  id: number;
  name: string;
  slug: string;
  address: string;
  city: string;
  state: string;
  latitude: number;
  longitude: number;
  hourly_rate: number;
  base_hourly_rate: number;
  additional_hour_rate: number;
  max_daily_rate: number;
  daily_max_rate: number;
  total_slots: number;
  available_slots: number;
  occupied_slots?: number;
  reserved_slots?: number;
  opening_hours: string;
  operating_hours: string;
  amenities: string[];
  image_url?: string;
  rating: number;
  distance_km: number;
  peak_multiplier: number;
  has_ev_charging: boolean;
  slots?: Slot[];
}

export interface Reservation {
  id: number;
  booking_code: string;
  facility_id: number;
  facility_name?: string;
  slot_id: number;
  slot_number?: string;
  vehicle_reg: string;
  license_plate: string;
  vehicle_type: string;
  start_time: string;
  end_time: string;
  duration_hours: number;
  total_amount: number;
  total_price: number;
  status: 'confirmed' | 'active' | 'completed' | 'cancelled' | string;
  created_at: string;
  slot?: Slot;
}

export interface ParkingSession {
  id: number;
  reservation_id?: number;
  facility_id: number;
  slot_id: number;
  vehicle_reg: string;
  license_plate: string;
  entry_gate: string;
  exit_gate?: string;
  entry_time: string;
  exit_time?: string;
  duration_minutes: number;
  total_charge: number;
  status: 'active' | 'completed' | string;
  slot?: Slot;
  facility?: Facility;
}

export interface Payment {
  id: number;
  transaction_id: string;
  amount: number;
  payment_method: string;
  status: 'success' | 'failed' | string;
  timestamp: string;
}

export interface Sensor {
  id: number;
  sensor_code: string;
  facility_id: number;
  slot_id?: number;
  status: string;
  distance_cm: number;
  is_occupied: boolean;
  last_ping: string;
  battery_level?: number;
  slot?: Slot;
}

export interface AppNotification {
  id: number;
  title: string;
  message: string;
  category: string;
  is_read: boolean;
  created_at: string;
}

export type Notification = AppNotification;
