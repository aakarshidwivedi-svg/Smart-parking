from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Vehicle
from ..schemas import UserRegister, UserLogin, Token, UserOut, VehicleCreate, VehicleOut
from ..auth import get_password_hash, verify_password, create_access_token, get_current_user
from typing import List

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/register", response_model=Token)
def register(user_in: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email is already registered")

    user = User(
        email=user_in.email,
        full_name=user_in.full_name,
        hashed_password=get_password_hash(user_in.password),
        phone=user_in.phone,
        role=user_in.role or "customer"
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # If vehicle registration provided, save initial vehicle
    if user_in.vehicle_reg:
        veh = Vehicle(
            user_id=user.id,
            registration_number=user_in.vehicle_reg.strip().upper(),
            vehicle_type=user_in.vehicle_type or "Sedan",
            is_default=True
        )
        db.add(veh)
        db.commit()

    access_token = create_access_token(data={"sub": user.email, "role": user.role, "id": user.id})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "phone": user.phone
        }
    }

@router.post("/login", response_model=Token)
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == login_data.email).first()
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    access_token = create_access_token(data={"sub": user.email, "role": user.role, "id": user.id})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "phone": user.phone
        }
    }

@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/vehicles", response_model=List[VehicleOut])
def get_user_vehicles(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Vehicle).filter(Vehicle.user_id == current_user.id).all()

@router.post("/vehicles", response_model=VehicleOut)
def add_vehicle(veh_in: VehicleCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.query(Vehicle).filter(Vehicle.registration_number == veh_in.registration_number.upper()).first()
    if existing:
        raise HTTPException(status_code=400, detail="Vehicle registration is already registered")

    veh = Vehicle(
        user_id=current_user.id,
        registration_number=veh_in.registration_number.upper(),
        vehicle_type=veh_in.vehicle_type,
        make_model=veh_in.make_model,
        is_default=veh_in.is_default
    )
    db.add(veh)
    db.commit()
    db.refresh(veh)
    return veh
