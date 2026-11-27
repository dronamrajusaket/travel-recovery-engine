from uuid import UUID

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from backend.database import engine, get_db
from backend.models import Hotel, RoomType


app = FastAPI(
    title="Travel Recovery Engine",
    description="Backend API for handling disrupted travel bookings",
    version="0.1.0"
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
            detail="Database connection failed"
        )


@app.get("/health/db-session")
def database_session_health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"database": "session working"}

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database session failed"
        )


@app.get("/hotels/{hotel_id}/room-types")
def get_hotel_room_types(
    hotel_id: UUID,
    db: Session = Depends(get_db)
):
    # Check whether the hotel exists
    hotel = db.get(Hotel, hotel_id)

    if hotel is None:
        raise HTTPException(
            status_code=404,
            detail="Hotel not found"
        )

    # Retrieve room types belonging to this hotel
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
                "base_price": room.base_price
            }
            for room in rooms
        ]
    }