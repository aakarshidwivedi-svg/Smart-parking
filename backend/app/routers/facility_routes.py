from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from ..models import Facility, Slot, Sensor
from ..schemas import FacilityOut, SlotOut, SensorOut

router = APIRouter(prefix="/api/facilities", tags=["Parking Facilities"])

@router.get("", response_model=List[FacilityOut])
def list_facilities(
    city: Optional[str] = None,
    query: Optional[str] = None,
    ev_only: bool = False,
    max_price: Optional[float] = None,
    db: Session = Depends(get_db)
):
    q = db.query(Facility)
    if city and city.lower() != "all":
        q = q.filter(Facility.city.ilike(f"%{city}%"))
    if query:
        q = q.filter((Facility.name.ilike(f"%{query}%")) | (Facility.address.ilike(f"%{query}%")))
    if max_price:
        q = q.filter(Facility.hourly_rate <= max_price)

    facilities = q.all()
    if ev_only:
        facilities = [f for f in facilities if "EV Charging" in (f.amenities or [])]
    return facilities

@router.get("/{facility_id}")
def get_facility_details(facility_id: int, db: Session = Depends(get_db)):
    facility = db.query(Facility).filter(Facility.id == facility_id).first()
    if not facility:
        raise HTTPException(status_code=404, detail="Parking facility not found")

    slots = db.query(Slot).filter(Slot.facility_id == facility_id).all()
    sensors = db.query(Sensor).filter(Sensor.facility_id == facility_id).all()

    # Calculate real-time counts
    avail_count = sum(1 for s in slots if s.status == "available")
    occ_count = sum(1 for s in slots if s.status == "occupied")
    res_count = sum(1 for s in slots if s.status == "reserved")

    facility_dict = {
        "id": facility.id,
        "name": facility.name,
        "slug": facility.slug,
        "address": facility.address,
        "city": facility.city,
        "state": facility.state,
        "latitude": facility.latitude,
        "longitude": facility.longitude,
        "hourly_rate": facility.hourly_rate,
        "additional_hour_rate": facility.additional_hour_rate,
        "max_daily_rate": facility.max_daily_rate,
        "total_slots": facility.total_slots,
        "available_slots": avail_count,
        "occupied_slots": occ_count,
        "reserved_slots": res_count,
        "opening_hours": facility.opening_hours,
        "amenities": facility.amenities,
        "image_url": facility.image_url,
        "rating": facility.rating,
    }

    return {
        **facility_dict,
        "facility": facility_dict,
        "slots": [
            {
                "id": s.id,
                "facility_id": s.facility_id,
                "slot_number": s.slot_number,
                "slot_type": s.slot_type,
                "status": s.status,
                "floor": s.floor,
                "sensor_id": s.sensor_id,
                "current_vehicle": s.current_vehicle,
                "hourly_rate": facility.hourly_rate
            } for s in slots
        ],
        "sensors": [
            {
                "id": s.id,
                "sensor_code": s.sensor_code,
                "facility_id": s.facility_id,
                "slot_id": s.slot_id,
                "status": s.status,
                "distance_cm": s.distance_cm,
                "is_occupied": s.is_occupied,
                "last_ping": s.last_ping
            } for s in sensors
        ],
        "metrics": {
            "occupancy_percentage": round((occ_count / facility.total_slots) * 100, 1) if facility.total_slots > 0 else 0,
            "total_slots": facility.total_slots,
            "available_slots": avail_count,
            "occupied_slots": occ_count,
            "reserved_slots": res_count
        }
    }
