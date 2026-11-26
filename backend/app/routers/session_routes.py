import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import ParkingSession, Reservation, Slot, Facility, Notification, Sensor
from ..schemas import CheckInRequest, CheckOutRequest, SessionOut
from ..os_engine.concurrency_core import concurrency_engine
from ..websocket_manager import ws_manager

router = APIRouter(prefix="/api/sessions", tags=["Parking Check-in & Check-out"])

@router.post("/check-in")
async def check_in(checkin_in: CheckInRequest, db: Session = Depends(get_db)):
    """
    Simulates parking entry gate:
    - Serializes passage via Gate Mutex Lock
    - Verifies booking code or locates an available slot for walk-in
    - Marks slot as occupied and spawns active parking session
    - Emits real-time WebSocket update
    """
    facility = db.query(Facility).filter(Facility.id == checkin_in.facility_id).first()
    if not facility:
        raise HTTPException(status_code=404, detail="Facility not found")

    # 1. Gate Mutex traversal
    concurrency_engine.request_gate_passage(checkin_in.gate, checkin_in.vehicle_reg, is_emergency=checkin_in.is_emergency)

    # 2. Check for active reservation
    reservation = None
    target_slot = None

    if checkin_in.booking_code:
        reservation = db.query(Reservation).filter(
            Reservation.booking_code == checkin_in.booking_code.upper().strip(),
            Reservation.facility_id == facility.id
        ).first()
        if not reservation:
            raise HTTPException(status_code=400, detail="Invalid booking code for this facility")
        target_slot = db.query(Slot).filter(Slot.id == reservation.slot_id).first()
    else:
        # Walk-in: assign first available slot
        target_slot = db.query(Slot).filter(
            Slot.facility_id == facility.id,
            Slot.status == "available"
        ).first()
        if not target_slot:
            # Enqueue vehicle in priority queue
            concurrency_engine.enqueue_vehicle(checkin_in.vehicle_reg, is_emergency=checkin_in.is_emergency)
            raise HTTPException(status_code=409, detail="Facility is full. Vehicle placed in OS Priority Waiting Queue.")

    if not target_slot:
        raise HTTPException(status_code=400, detail="No parking bay available")

    # 3. Update Slot and Sensor states
    target_slot.status = "occupied"
    target_slot.current_vehicle = checkin_in.vehicle_reg.upper()
    target_slot.occupied_since = datetime.datetime.utcnow()

    sensor = db.query(Sensor).filter(Sensor.slot_id == target_slot.id).first()
    if sensor:
        sensor.status = "detecting"
        sensor.distance_cm = 42.0  # Vehicle ultrasonic detection range
        sensor.is_occupied = True
        sensor.last_ping = datetime.datetime.utcnow()

    # 4. Create Active Parking Session
    session = ParkingSession(
        reservation_id=reservation.id if reservation else None,
        facility_id=facility.id,
        slot_id=target_slot.id,
        vehicle_reg=checkin_in.vehicle_reg.upper(),
        entry_gate=checkin_in.gate,
        entry_time=datetime.datetime.utcnow(),
        status="active"
    )
    db.add(session)

    if reservation:
        reservation.status = "active"

    db.commit()
    db.refresh(session)

    # Broadcast live updates
    await ws_manager.broadcast("slot_updated", {
        "facility_id": facility.id,
        "slot_id": target_slot.id,
        "slot_number": target_slot.slot_number,
        "status": "occupied",
        "vehicle": checkin_in.vehicle_reg.upper()
    })
    await ws_manager.broadcast("gate_event", {
        "gate": checkin_in.gate,
        "type": "entry",
        "vehicle": checkin_in.vehicle_reg.upper(),
        "is_emergency": checkin_in.is_emergency
    })

    return {
        "session_id": session.id,
        "facility_name": facility.name,
        "slot_number": target_slot.slot_number,
        "vehicle_reg": session.vehicle_reg,
        "entry_time": session.entry_time,
        "gate": checkin_in.gate,
        "message": f"Welcome! Park into Bay {target_slot.slot_number}."
    }

@router.post("/check-out")
async def check_out(checkout_in: CheckOutRequest, db: Session = Depends(get_db)):
    """
    Simulates parking exit gate:
    - Finds active session for vehicle
    - Traverses Exit Gate Mutex
    - Computes elapsed duration and parking charges
    - Prepares simulated payment checkout
    """
    session = db.query(ParkingSession).filter(
        ParkingSession.vehicle_reg == checkout_in.vehicle_reg.upper(),
        ParkingSession.facility_id == checkout_in.facility_id,
        ParkingSession.status == "active"
    ).order_by(ParkingSession.entry_time.desc()).first()

    if not session:
        raise HTTPException(status_code=404, detail="No active parking session found for this vehicle at this facility")

    facility = db.query(Facility).filter(Facility.id == checkout_in.facility_id).first()
    slot = db.query(Slot).filter(Slot.id == session.slot_id).first()

    # Pass through Exit Gate Mutex
    concurrency_engine.request_gate_passage(checkout_in.gate, checkout_in.vehicle_reg)

    now = datetime.datetime.utcnow()
    duration_minutes = max(1.0, (now - session.entry_time).total_seconds() / 60.0)
    duration_hours = max(1.0, duration_minutes / 60.0)

    # Calculate Fare Breakdown
    base_fare = facility.hourly_rate
    extra_fare = max(0.0, duration_hours - 1.0) * facility.additional_hour_rate
    total_charge = min(facility.max_daily_rate, base_fare + extra_fare)

    session.exit_gate = checkout_in.gate
    session.exit_time = now
    session.duration_minutes = round(duration_minutes, 1)
    session.total_charge = round(total_charge, 2)
    session.status = "completed"

    # Release Slot & Sensor
    if slot:
        slot.status = "available"
        slot.current_vehicle = None
        slot.occupied_since = None
        concurrency_engine.release_hold(str(slot.id))

    sensor = db.query(Sensor).filter(Sensor.slot_id == slot.id).first() if slot else None
    if sensor:
        sensor.status = "idle"
        sensor.distance_cm = 320.0  # Clear ultrasonic reading
        sensor.is_occupied = False
        sensor.last_ping = now

    facility.available_slots = min(facility.total_slots, facility.available_slots + 1)
    db.commit()

    # Broadcast slot release
    if slot:
        await ws_manager.broadcast("slot_updated", {
            "facility_id": facility.id,
            "slot_id": slot.id,
            "slot_number": slot.slot_number,
            "status": "available",
            "vehicle": None
        })

    return {
        "session_id": session.id,
        "vehicle_reg": session.vehicle_reg,
        "entry_time": session.entry_time,
        "exit_time": session.exit_time,
        "duration_minutes": session.duration_minutes,
        "total_charge": session.total_charge,
        "exit_gate": checkout_in.gate,
        "message": f"Exit gate opened. Total duration: {session.duration_minutes} min. Total Fare: ₹{session.total_charge}"
    }

@router.get("/active")
def get_active_sessions(facility_id: int = None, db: Session = Depends(get_db)):
    q = db.query(ParkingSession).filter(ParkingSession.status == "active")
    if facility_id:
        q = q.filter(ParkingSession.facility_id == facility_id)
    return q.all()
