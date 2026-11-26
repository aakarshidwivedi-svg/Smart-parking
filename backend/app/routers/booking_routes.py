import datetime
import random
import string
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import User, Facility, Slot, Reservation, Notification
from ..schemas import ReservationCreate, ReservationOut
from ..auth import get_current_user
from ..os_engine.concurrency_core import concurrency_engine
from ..websocket_manager import ws_manager

router = APIRouter(prefix="/api/bookings", tags=["Reservations"])

def generate_booking_code() -> str:
    digits = ''.join(random.choices(string.digits, k=6))
    return f"PKF-{digits}"

@router.post("", response_model=ReservationOut)
async def create_booking(
    booking_in: ReservationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    facility = db.query(Facility).filter(Facility.id == booking_in.facility_id).first()
    if not facility:
        raise HTTPException(status_code=404, detail="Facility not found")

    slot = db.query(Slot).filter(Slot.id == booking_in.slot_id, Slot.facility_id == booking_in.facility_id).first()
    if not slot:
        raise HTTPException(status_code=404, detail="Slot not found")

    # 1. ATOMIC MUTEX CONCURRENCY CHECK
    # Enforces mutual exclusion in-memory so two simultaneous HTTP requests cannot acquire the same slot
    lock_acquired = concurrency_engine.atomic_reserve_slot(str(slot.id), booking_in.vehicle_reg, hold_seconds=booking_in.duration_hours * 3600)
    if not lock_acquired or slot.status != "available":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Slot was just reserved by another customer or is currently occupied (Mutual Exclusion Lock Enforced)"
        )

    # 2. Calculate Fare Breakdown
    hours = max(1.0, booking_in.duration_hours)
    base_fare = facility.hourly_rate
    extra_fare = max(0.0, hours - 1.0) * facility.additional_hour_rate
    total_fare = min(facility.max_daily_rate, base_fare + extra_fare)

    start_t = booking_in.start_time or datetime.datetime.utcnow()
    end_t = start_t + datetime.timedelta(hours=hours)
    booking_code = generate_booking_code()

    try:
        # Update Slot Status
        slot.status = "reserved"
        slot.current_vehicle = booking_in.vehicle_reg.upper()

        reservation = Reservation(
            booking_code=booking_code,
            user_id=current_user.id,
            facility_id=facility.id,
            slot_id=slot.id,
            vehicle_reg=booking_in.vehicle_reg.upper(),
            start_time=start_t,
            end_time=end_t,
            duration_hours=hours,
            total_amount=total_fare,
            status="confirmed"
        )
        db.add(reservation)

        # Create In-App Notification
        note = Notification(
            user_id=current_user.id,
            title="Booking Confirmed",
            message=f"Reserved slot {slot.slot_number} at {facility.name}. Booking ID: {booking_code}",
            category="booking"
        )
        db.add(note)

        # Update Facility counts
        facility.available_slots = max(0, facility.available_slots - 1)
        db.commit()
        db.refresh(reservation)

        # Broadcast live slot update over WebSocket
        await ws_manager.broadcast("slot_updated", {
            "facility_id": facility.id,
            "slot_id": slot.id,
            "slot_number": slot.slot_number,
            "status": "reserved",
            "vehicle": booking_in.vehicle_reg.upper()
        })

        return {
            "id": reservation.id,
            "booking_code": reservation.booking_code,
            "facility_id": reservation.facility_id,
            "facility_name": facility.name,
            "slot_id": reservation.slot_id,
            "slot_number": slot.slot_number,
            "vehicle_reg": reservation.vehicle_reg,
            "vehicle_type": reservation.vehicle_type,
            "start_time": reservation.start_time,
            "end_time": reservation.end_time,
            "duration_hours": reservation.duration_hours,
            "total_amount": reservation.total_amount,
            "status": reservation.status,
            "created_at": reservation.created_at
        }

    except Exception as e:
        db.rollback()
        concurrency_engine.release_hold(str(slot.id))
        raise HTTPException(status_code=500, detail=f"Booking error: {str(e)}")

@router.get("/my", response_model=List[ReservationOut])
def get_my_bookings(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    bookings = db.query(Reservation).filter(Reservation.user_id == current_user.id).order_by(Reservation.created_at.desc()).all()
    out = []
    for b in bookings:
        facility = db.query(Facility).filter(Facility.id == b.facility_id).first()
        slot = db.query(Slot).filter(Slot.id == b.slot_id).first()
        out.append({
            "id": b.id,
            "booking_code": b.booking_code,
            "facility_id": b.facility_id,
            "facility_name": facility.name if facility else "Unknown Facility",
            "slot_id": b.slot_id,
            "slot_number": slot.slot_number if slot else "N/A",
            "vehicle_reg": b.vehicle_reg,
            "vehicle_type": b.vehicle_type,
            "start_time": b.start_time,
            "end_time": b.end_time,
            "duration_hours": b.duration_hours,
            "total_amount": b.total_amount,
            "status": b.status,
            "created_at": b.created_at
        })
    return out

@router.post("/{booking_id}/cancel")
async def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    booking = db.query(Reservation).filter(Reservation.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Unauthorized")

    if booking.status in ("completed", "cancelled"):
        raise HTTPException(status_code=400, detail="Booking is already closed")

    booking.status = "cancelled"
    slot = db.query(Slot).filter(Slot.id == booking.slot_id).first()
    facility = db.query(Facility).filter(Facility.id == booking.facility_id).first()

    if slot and slot.status == "reserved":
        slot.status = "available"
        slot.current_vehicle = None
        concurrency_engine.release_hold(str(slot.id))

    if facility:
        facility.available_slots = min(facility.total_slots, facility.available_slots + 1)

    db.add(Notification(
        user_id=booking.user_id,
        title="Reservation Cancelled",
        message=f"Booking {booking.booking_code} was successfully cancelled.",
        category="booking"
    ))
    db.commit()

    if slot and facility:
        await ws_manager.broadcast("slot_updated", {
            "facility_id": facility.id,
            "slot_id": slot.id,
            "slot_number": slot.slot_number,
            "status": "available",
            "vehicle": None
        })

    return {"message": "Reservation cancelled successfully", "booking_code": booking.booking_code}
