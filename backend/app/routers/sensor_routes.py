from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Sensor
from ..schemas import SensorOut
from typing import List

router = APIRouter(prefix="/api/sensors", tags=["IoT Ultrasonic Sensors"])

@router.get("", response_model=List[SensorOut])
def list_sensors(facility_id: int = None, db: Session = Depends(get_db)):
    q = db.query(Sensor)
    if facility_id:
        q = q.filter(Sensor.facility_id == facility_id)
    return q.limit(50).all()
