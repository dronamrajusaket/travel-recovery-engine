
from sqlalchemy import select

from backend.database import SessionLocal
from backend.models import Hotel, RoomType


def read_hotel_rooms():
    with SessionLocal() as db:

        # Find the hotel by name
        hotel = db.scalar(
            select(Hotel).where(
                Hotel.name == "Amsterdam Central Hotel"
            )
        )

        if hotel is None:
            print("Hotel not found")
            return

        print(f"\nRoom types at {hotel.name}:")

        # Find room types belonging to this hotel
        rooms = db.scalars(
            select(RoomType)
            .where(RoomType.hotel_id == hotel.id)
            .order_by(RoomType.base_price)
        ).all()

        for room in rooms:
            print(
                f"{room.name} | "
                f"Guests: {room.max_guests} | "
                f"Price: €{room.base_price:.2f}"
            )


if __name__ == "__main__":
    read_hotel_rooms()
