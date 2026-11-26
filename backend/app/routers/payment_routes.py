import datetime
import random
import string
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Payment, Reservation, Notification
from ..schemas import PaymentCreate, PaymentOut
from ..auth import get_current_user

router = APIRouter(prefix="/api/payments", tags=["Simulated Payment Gateway"])

def generate_txn_id() -> str:
    rnd = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
    return f"TXN_SIM_{rnd}"

@router.post("/checkout", response_model=PaymentOut)
def process_simulated_payment(
    payment_in: PaymentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if payment_in.simulate_failure:
        raise HTTPException(status_code=402, detail="Simulated Payment Failed: Card declined or UPI pin rejected by mock gateway.")

    txn_id = generate_txn_id()
    payment = Payment(
        reservation_id=payment_in.reservation_id,
        user_id=current_user.id,
        transaction_id=txn_id,
        amount=payment_in.amount,
        payment_method=payment_in.payment_method,
        status="success",
        timestamp=datetime.datetime.utcnow()
    )
    db.add(payment)

    if payment_in.reservation_id:
        res = db.query(Reservation).filter(Reservation.id == payment_in.reservation_id).first()
        if res:
            res.status = "confirmed"

    # Notification
    note = Notification(
        user_id=current_user.id,
        title="Payment Successful (Simulated)",
        message=f"Received ₹{payment_in.amount:.2f} via {payment_in.payment_method}. Transaction Ref: {txn_id}",
        category="payment"
    )
    db.add(note)
    db.commit()
    db.refresh(payment)

    return payment

@router.get("/history")
def get_payment_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Payment).filter(Payment.user_id == current_user.id).order_by(Payment.timestamp.desc()).all()
