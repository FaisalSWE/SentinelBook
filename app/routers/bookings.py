from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import and_
from sqlalchemy.orm import Session
from app.auth import get_current_user
from app.database import get_db
from app.models.db_models import Booking, Resource, User
from app.models.schemas import BookingCreate, BookingResponse

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.post("/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(payload: BookingCreate, db: Session = Depends(get_db)):
    try:
        # 1. Lock the resource row FIRST (before any plain SELECT) to avoid stale REPEATABLE READ snapshots
        resource = (
            db.query(Resource)
            .filter(Resource.id == payload.resource_id, Resource.is_active.is_(True))
            .with_for_update()
            .first()
        )
        if not resource:
            raise HTTPException(status_code=404, detail="Active resource not found")

        # 2. Verify user exists
        user = db.query(User).filter(User.id == payload.user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # 3. Check for overlapping confirmed bookings using our composite index
        conflict = (
            db.query(Booking)
            .filter(
                and_(
                    Booking.resource_id == payload.resource_id,
                    Booking.status == "confirmed",
                    Booking.start_time < payload.end_time,
                    Booking.end_time > payload.start_time,
                )
            )
            .first()
        )
        if conflict:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Resource is already booked for this time slot",
            )

        # 4. Create the booking inside the same atomic transaction
        new_booking = Booking(
            user_id=payload.user_id,
            resource_id=payload.resource_id,
            start_time=payload.start_time,
            end_time=payload.end_time,
            status="confirmed",
        )
        db.add(new_booking)
        db.commit()
        db.refresh(new_booking)
        return new_booking

    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Internal server error while creating booking",
        )

@router.patch("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to cancel this booking")
    if booking.status == "cancelled":
        raise HTTPException(status_code=400, detail="Booking is already cancelled")

    booking.status = "cancelled"
    db.commit()
    db.refresh(booking)
    return booking


@router.get("/", response_model=list[BookingResponse])
def list_bookings(db: Session = Depends(get_db)):
    return db.query(Booking).all()


@router.patch("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.status == "cancelled":
        raise HTTPException(status_code=400, detail="Booking is already cancelled")

    booking.status = "cancelled"
    db.commit()
    db.refresh(booking)
    return booking