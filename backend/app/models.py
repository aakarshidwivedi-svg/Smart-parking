import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
)
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="customer")  # "customer", "admin"
    phone = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    vehicles = relationship("Vehicle", back_populates="owner", cascade="all, delete-orphan")
    reservations = relationship("Reservation", back_populates="user")
    payments = relationship("Payment", back_populates="user")
    notifications = relationship("Notification", back_populates="user")


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    registration_number = Column(String, unique=True, index=True, nullable=False)
    vehicle_type = Column(String, default="Sedan")  # "Sedan", "SUV", "EV", "Ambulance", "Motorcycle"
    make_model = Column(String, nullable=True)
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    owner = relationship("User", back_populates="vehicles")


class Facility(Base):
    __tablename__ = "facilities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    slug = Column(String, unique=True, index=True)
    address = Column(String, nullable=False)
    city = Column(String, nullable=False, index=True)
    state = Column(String, default="India")
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    hourly_rate = Column(Float, default=30.0)
    additional_hour_rate = Column(Float, default=20.0)
    max_daily_rate = Column(Float, default=150.0)
    total_slots = Column(Integer, default=20)
    available_slots = Column(Integer, default=20)
    opening_hours = Column(String, default="24/7 Open")
    amenities = Column(JSON, default=list)  # ["EV Charging", "Covered", "CCTV", "Valet"]
    image_url = Column(String, nullable=True)
    rating = Column(Float, default=4.8)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    slots = relationship("Slot", back_populates="facility", cascade="all, delete-orphan")
    reservations = relationship("Reservation", back_populates="facility")
    sessions = relationship("ParkingSession", back_populates="facility")


class Slot(Base):
    __tablename__ = "slots"

    id = Column(Integer, primary_key=True, index=True)
    facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    slot_number = Column(String, nullable=False, index=True)  # e.g., "A-01", "B-04"
    slot_type = Column(String, default="regular")  # "regular", "ev", "accessible", "vip"
    status = Column(String, default="available")  # "available", "occupied", "reserved", "maintenance"
    floor = Column(String, default="Ground Floor")
    sensor_id = Column(String, nullable=True)
    current_vehicle = Column(String, nullable=True)
    occupied_since = Column(DateTime, nullable=True)

    facility = relationship("Facility", back_populates="slots")
    reservations = relationship("Reservation", back_populates="slot")


class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, index=True)
    booking_code = Column(String, unique=True, index=True, nullable=False)  # e.g. "PKF-938210"
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    slot_id = Column(Integer, ForeignKey("slots.id"), nullable=False)
    vehicle_reg = Column(String, nullable=False)
    vehicle_type = Column(String, default="Sedan")
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    duration_hours = Column(Float, default=2.0)
    total_amount = Column(Float, nullable=False)
    status = Column(String, default="confirmed")  # "confirmed", "active", "completed", "cancelled"
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="reservations")
    facility = relationship("Facility", back_populates="reservations")
    slot = relationship("Slot", back_populates="reservations")
    session = relationship("ParkingSession", back_populates="reservation", uselist=False)
    payment = relationship("Payment", back_populates="reservation", uselist=False)


class ParkingSession(Base):
    __tablename__ = "parking_sessions"

    id = Column(Integer, primary_key=True, index=True)
    reservation_id = Column(Integer, ForeignKey("reservations.id"), nullable=True)
    facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    slot_id = Column(Integer, ForeignKey("slots.id"), nullable=False)
    vehicle_reg = Column(String, nullable=False, index=True)
    entry_gate = Column(String, default="Entry A")
    exit_gate = Column(String, nullable=True)
    entry_time = Column(DateTime, default=datetime.datetime.utcnow)
    exit_time = Column(DateTime, nullable=True)
    duration_minutes = Column(Float, default=0.0)
    total_charge = Column(Float, default=0.0)
    status = Column(String, default="active")  # "active", "completed"

    facility = relationship("Facility", back_populates="sessions")
    reservation = relationship("Reservation", back_populates="session")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    reservation_id = Column(Integer, ForeignKey("reservations.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    transaction_id = Column(String, unique=True, index=True, nullable=False)  # e.g., "TXN_SIM_9482918"
    amount = Column(Float, nullable=False)
    payment_method = Column(String, default="UPI / Card")
    status = Column(String, default="success")  # "success", "failed"
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="payments")
    reservation = relationship("Reservation", back_populates="payment")


class Sensor(Base):
    __tablename__ = "sensors"

    id = Column(Integer, primary_key=True, index=True)
    sensor_code = Column(String, unique=True, index=True, nullable=False)  # e.g. "IOT_SNSR_01"
    facility_id = Column(Integer, ForeignKey("facilities.id"), nullable=False)
    slot_id = Column(Integer, ForeignKey("slots.id"), nullable=True)
    status = Column(String, default="active")  # "active", "detecting", "idle"
    distance_cm = Column(Float, default=320.0)
    is_occupied = Column(Boolean, default=False)
    last_ping = Column(DateTime, default=datetime.datetime.utcnow)


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String, default="booking")  # "booking", "payment", "session", "alert"
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="notifications")
