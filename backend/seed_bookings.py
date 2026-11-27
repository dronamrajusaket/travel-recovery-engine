
from datetime import date
from decimal import Decimal

from sqlalchemy import select

from backend.database import SessionLocal
from backend.models import Traveller, Hotel, RoomType, Booking, BookingRoom


def seed_booking():
    with SessionLocal() as db:
        traveller = db.scalar(
            select(Traveller).where(
                Traveller.email == "alex.morgan@example.com"
            )
        )

        hotel = db.scalar(
            select(Hotel).where(
                Hotel.name == "Amsterdam Central Hotel"
            )
        )

        if traveller is None or hotel is None:
            print("Traveller or hotel not found. Seed basic data first.")
            return

        standard_room = db.scalar(
            select(RoomType).where(
                RoomType.hotel_id == hotel.id,
                RoomType.name == "Standard Double"
            )
        )

        if standard_room is None:
            print("Standard Double room type not found.")
            return

        booking = Booking(
            traveller_id=traveller.id,
            hotel_id=hotel.id,
            check_in=date(2026, 12, 10),
            check_out=date(2026, 12, 13),
            status="CONFIRMED",
            total_price=Decimal("240.00"),
            allow_split_accommodation=False
        )

        db.add(booking)
        db.flush()

        room_allocation = BookingRoom(
            booking_id=booking.id,
            hotel_id=hotel.id,
            room_type_id=standard_room.id,
            guest_count=2
        )

        db.add(room_allocation)
        db.commit()

        print("Sample booking created successfully!")
        print(f"Booking ID: {booking.id}")
        print(f"Hotel: {hotel.name}")
        print(f"Traveller: {traveller.name}")
        print(f"Room type: {standard_room.name}")
        print(f"Guests: {room_allocation.guest_count}")


if __name__ == "__main__":
    seed_booking()
