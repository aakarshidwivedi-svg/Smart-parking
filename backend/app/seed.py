import datetime
from .database import engine, Base, SessionLocal
from .models import User, Vehicle, Facility, Slot, Sensor, Reservation, ParkingSession, Payment, Notification
from .auth import get_password_hash

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Check if already seeded
    if db.query(Facility).count() > 0:
        db.close()
        return

    print("Seeding database with production mobility data...")

    # 1. Admin & Customer Users
    admin = User(
        email="admin@parkflow.in",
        full_name="ParkFlow Operations Admin",
        hashed_password=get_password_hash("Admin@123"),
        role="admin",
        phone="+91 98200 12345"
    )
    customer = User(
        email="rahul.sharma@gmail.com",
        full_name="Rahul Sharma",
        hashed_password=get_password_hash("Customer@123"),
        role="customer",
        phone="+91 98111 87654"
    )
    db.add(admin)
    db.add(customer)
    db.commit()
    db.refresh(admin)
    db.refresh(customer)

    # 2. Vehicles
    v1 = Vehicle(user_id=customer.id, registration_number="MH-02-CZ-9912", vehicle_type="EV", make_model="Tata Nexon EV Max", is_default=True)
    v2 = Vehicle(user_id=customer.id, registration_number="DL-03-AQ-4421", vehicle_type="SUV", make_model="Hyundai Creta", is_default=False)
    db.add_all([v1, v2])
    db.commit()

    # 3. Facilities
    facilities_data = [
        {
            "name": "ParkFlow Hub — Bandra Kurla Complex (BKC)",
            "slug": "bkc-mumbai",
            "address": "G-Block, Near Bharat Diamond Bourse, BKC",
            "city": "Mumbai",
            "state": "Maharashtra",
            "latitude": 19.0657,
            "longitude": 72.8688,
            "hourly_rate": 40.0,
            "additional_hour_rate": 25.0,
            "max_daily_rate": 200.0,
            "total_slots": 15,
            "opening_hours": "24/7 Open",
            "amenities": ["EV Fast Charging", "Covered Parking", "24/7 CCTV & Security", "Valet Assistance", "Restrooms"],
            "image_url": "https://images.unsplash.com/photo-1506521781263-d8422e82f27a?auto=format&fit=crop&w=1200&q=80",
            "rating": 4.9
        },
        {
            "name": "ParkFlow TechPark — Indiranagar 100ft Rd",
            "slug": "indiranagar-bangalore",
            "address": "100 Feet Road, Near Metro Station, Indiranagar",
            "city": "Bangalore",
            "state": "Karnataka",
            "latitude": 12.9784,
            "longitude": 77.6408,
            "hourly_rate": 30.0,
            "additional_hour_rate": 20.0,
            "max_daily_rate": 150.0,
            "total_slots": 12,
            "opening_hours": "06:00 AM - 11:30 PM",
            "amenities": ["EV Charging", "Covered Parking", "CCTV", "Metro Shuttle"],
            "image_url": "https://images.unsplash.com/photo-1590674899484-d5640e854abe?auto=format&fit=crop&w=1200&q=80",
            "rating": 4.8
        },
        {
            "name": "ParkFlow Metro — Connaught Place (Inner Circle)",
            "slug": "cp-delhi",
            "address": "Block B, Radial Road 2, Connaught Place",
            "city": "Delhi",
            "state": "Delhi NCR",
            "latitude": 28.6315,
            "longitude": 77.2167,
            "hourly_rate": 35.0,
            "additional_hour_rate": 20.0,
            "max_daily_rate": 180.0,
            "total_slots": 14,
            "opening_hours": "24/7 Open",
            "amenities": ["Covered Parking", "Security Guards", "CCTV", "Car Wash Service"],
            "image_url": "https://images.unsplash.com/photo-1573348722427-f1d6819fdf98?auto=format&fit=crop&w=1200&q=80",
            "rating": 4.7
        },
        {
            "name": "ParkFlow CyberHub — DLF Cyber City",
            "slug": "cyberhub-gurgaon",
            "address": "DLF Phase 2, Sector 24, Cyber City",
            "city": "Gurgaon",
            "state": "Haryana",
            "latitude": 28.4952,
            "longitude": 77.0892,
            "hourly_rate": 45.0,
            "additional_hour_rate": 30.0,
            "max_daily_rate": 220.0,
            "total_slots": 12,
            "opening_hours": "24/7 Open",
            "amenities": ["EV Fast Charging", "Valet Parking", "Automated Number Plate Recognition", "Covered"],
            "image_url": "https://images.unsplash.com/photo-1562920616-01a6136a5416?auto=format&fit=crop&w=1200&q=80",
            "rating": 4.9
        }
    ]

    for f_data in facilities_data:
        fac = Facility(
            name=f_data["name"],
            slug=f_data["slug"],
            address=f_data["address"],
            city=f_data["city"],
            state=f_data["state"],
            latitude=f_data["latitude"],
            longitude=f_data["longitude"],
            hourly_rate=f_data["hourly_rate"],
            additional_hour_rate=f_data["additional_hour_rate"],
            max_daily_rate=f_data["max_daily_rate"],
            total_slots=f_data["total_slots"],
            available_slots=f_data["total_slots"],
            opening_hours=f_data["opening_hours"],
            amenities=f_data["amenities"],
            image_url=f_data["image_url"],
            rating=f_data["rating"]
        )
        db.add(fac)
        db.commit()
        db.refresh(fac)

        # Generate Slots & Sensors for each facility
        for i in range(1, fac.total_slots + 1):
            if i in (1, 2):
                stype = "ev"
                label = f"EV-{i:02d}"
            elif i == 3:
                stype = "accessible"
                label = f"AC-01"
            elif i == 4:
                stype = "vip"
                label = f"VIP-01"
            else:
                stype = "regular"
                label = f"A-{i:02d}"

            snsr_code = f"IOT_S{fac.id}_{i:02d}"
            slot = Slot(
                facility_id=fac.id,
                slot_number=label,
                slot_type=stype,
                status="available",
                floor="Level 1" if i > 8 else "Ground Floor",
                sensor_id=snsr_code
            )
            db.add(slot)
            db.commit()
            db.refresh(slot)

            sensor = Sensor(
                sensor_code=snsr_code,
                facility_id=fac.id,
                slot_id=slot.id,
                status="active",
                distance_cm=320.0,
                is_occupied=False,
                last_ping=datetime.datetime.utcnow()
            )
            db.add(sensor)
        db.commit()

    # Seed an active reservation and completed payment for demo
    bkc = db.query(Facility).filter(Facility.slug == "bkc-mumbai").first()
    ev_slot = db.query(Slot).filter(Slot.facility_id == bkc.id, Slot.slot_type == "ev").first()
    if ev_slot:
        ev_slot.status = "reserved"
        ev_slot.current_vehicle = v1.registration_number
        bkc.available_slots -= 1

        res = Reservation(
            booking_code="PKF-881920",
            user_id=customer.id,
            facility_id=bkc.id,
            slot_id=ev_slot.id,
            vehicle_reg=v1.registration_number,
            vehicle_type="EV",
            start_time=datetime.datetime.utcnow(),
            end_time=datetime.datetime.utcnow() + datetime.timedelta(hours=3),
            duration_hours=3.0,
            total_amount=90.0,
            status="confirmed"
        )
        db.add(res)
        db.commit()
        db.refresh(res)

        payment = Payment(
            reservation_id=res.id,
            user_id=customer.id,
            transaction_id="TXN_SIM_BKC982103",
            amount=90.0,
            payment_method="UPI (GPay / PhonePe)",
            status="success"
        )
        db.add(payment)

        note = Notification(
            user_id=customer.id,
            title="Active Booking Ready",
            message=f"Your EV reservation at {bkc.name} for bay {ev_slot.slot_number} is active.",
            category="booking"
        )
        db.add(note)
        db.commit()

    db.close()
    print("Database seeding completed successfully!")

if __name__ == "__main__":
    seed_database()
