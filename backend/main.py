
from uuid import UUID

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from backend.database import engine, get_db
from backend.models import Hotel, RoomType, RecoveryTargetRoom
from backend.services.recovery_service import start_recovery


app = FastAPI(
    title="Travel Recovery Engine",
    description="Backend API for handling disrupted travel bookings",
    version="0.1.0",
)


@app.get("/")
def root():
    return {"message": "Travel Recovery Engine API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/health/db")
def database_health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {"database": "connected"}

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed",
        )


@app.get("/health/db-session")
def database_session_health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"database": "session working"}

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database session failed",
        )


@app.get("/hotels/{hotel_id}/room-types")
def get_hotel_room_types(
    hotel_id: UUID,
    db: Session = Depends(get_db),
):
    # Check whether the hotel exists.
    hotel = db.get(Hotel, hotel_id)

    if hotel is None:
        raise HTTPException(
            status_code=404,
            detail="Hotel not found",
        )

    # Retrieve room types belonging to this hotel.
    rooms = db.scalars(
        select(RoomType)
        .where(RoomType.hotel_id == hotel_id)
        .order_by(RoomType.base_price)
    ).all()

    return {
        "hotel": hotel.name,
        "room_types": [
            {
                "id": str(room.id),
                "name": room.name,
                "max_guests": room.max_guests,
                "base_price": room.base_price,
            }
            for room in rooms
        ],
    }


@app.post("/disruptions/{disruption_id}/recovery-attempts")
def create_recovery_attempt(
    disruption_id: UUID,
    db: Session = Depends(get_db),
):
    try:
        attempt = start_recovery(db, disruption_id)

        target_room_ids = db.scalars(
            select(RecoveryTargetRoom.booking_room_id).where(
                RecoveryTargetRoom.recovery_attempt_id == attempt.id
            )
        ).all()

        return {
            "message": "Recovery attempt created successfully",
            "attempt_id": str(attempt.id),
            "disruption_id": str(attempt.disruption_id),
            "recovery_scope": attempt.recovery_scope,
            "status": attempt.status,
            "target_room_ids": [
                str(room_id) for room_id in target_room_ids
            ],
        }

    except ValueError as error:
        status_code = (
            404 if str(error) == "Disruption not found" else 409
        )

        raise HTTPException(
            status_code=status_code,
            detail=str(error),
        )
