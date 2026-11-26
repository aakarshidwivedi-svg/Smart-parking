from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# --- Auth Schemas ---
class UserRegister(BaseModel):
    email: str
    full_name: str
    password: str
    phone: Optional[str] = None
    role: Optional[str] = "customer"
    vehicle_reg: Optional[str] = None
    vehicle_type: Optional[str] = "Sedan"

class UserLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: Dict[str, Any]

class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    phone: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True

# --- Vehicle Schemas ---
class VehicleCreate(BaseModel):
    registration_number: str
    vehicle_type: str = "Sedan"
    make_model: Optional[str] = None
    is_default: Optional[bool] = False

class VehicleOut(BaseModel):
    id: int
    registration_number: str
    vehicle_type: str
    make_model: Optional[str]
    is_default: bool
    class Config:
        from_attributes = True

# --- Facility Schemas ---
class FacilityBase(BaseModel):
    name: str
    slug: str
    address: str
    city: str
    state: str = "India"
    latitude: float
    longitude: float
    hourly_rate: float
    additional_hour_rate: float
    max_daily_rate: float
    total_slots: int
    opening_hours: str
    amenities: List[str]
    image_url: Optional[str] = None
    rating: float = 4.8

class FacilityCreate(FacilityBase):
    pass

class FacilityOut(FacilityBase):
    id: int
    available_slots: int
    created_at: datetime
    class Config:
        from_attributes = True

# --- Slot Schemas ---
class SlotCreate(BaseModel):
    slot_number: str
    slot_type: str = "regular"
    floor: str = "Ground Floor"

class SlotOut(BaseModel):
    id: int
    facility_id: int
    slot_number: str
    slot_type: str
    status: str
    floor: str
    sensor_id: Optional[str]
    current_vehicle: Optional[str]
    class Config:
        from_attributes = True

# --- Reservation Schemas ---
class ReservationCreate(BaseModel):
    facility_id: int
    slot_id: int
    vehicle_reg: str
    duration_hours: float = 2.0
    start_time: Optional[datetime] = None

class ReservationOut(BaseModel):
    id: int
    booking_code: str
    facility_id: int
    facility_name: Optional[str] = None
    slot_id: int
    slot_number: Optional[str] = None
    vehicle_reg: str
    vehicle_type: str
    start_time: datetime
    end_time: datetime
    duration_hours: float
    total_amount: float
    status: str
    created_at: datetime
    class Config:
        from_attributes = True

# --- Session / Gate Schemas ---
class CheckInRequest(BaseModel):
    booking_code: Optional[str] = None
    vehicle_reg: str
    facility_id: int
    gate: str = "Entry A"
    is_emergency: bool = False

class CheckOutRequest(BaseModel):
    vehicle_reg: str
    facility_id: int
    gate: str = "Exit A"

class SessionOut(BaseModel):
    id: int
    reservation_id: Optional[int]
    facility_id: int
    slot_id: int
    vehicle_reg: str
    entry_gate: str
    exit_gate: Optional[str]
    entry_time: datetime
    exit_time: Optional[datetime]
    duration_minutes: float
    total_charge: float
    status: str
    class Config:
        from_attributes = True

# --- Payment Schemas ---
class PaymentCreate(BaseModel):
    reservation_id: Optional[int] = None
    amount: float
    payment_method: str = "UPI"
    simulate_failure: bool = False

class PaymentOut(BaseModel):
    id: int
    transaction_id: str
    amount: float
    payment_method: str
    status: str
    timestamp: datetime
    class Config:
        from_attributes = True

# --- Notification Schemas ---
class NotificationOut(BaseModel):
    id: int
    title: str
    message: str
    category: str
    is_read: bool
    created_at: datetime
    class Config:
        from_attributes = True

# --- Sensor Schemas ---
class SensorOut(BaseModel):
    id: int
    sensor_code: str
    facility_id: int
    slot_id: Optional[int]
    status: str
    distance_cm: float
    is_occupied: bool
    last_ping: datetime
    class Config:
        from_attributes = True
