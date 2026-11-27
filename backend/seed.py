
from backend.database import SessionLocal
from backend.models import Traveller, Hotel, RoomType


def seed_database():
    with SessionLocal() as db:
        # Create a sample traveller
        traveller = Traveller(
            name="Alex Morgan",
            email="alex.morgan@example.com"
        )

        # Create a sample hotel
        hotel = Hotel(
            name="Amsterdam Central Hotel",
            address="Damrak 1",
            city="Amsterdam",
            country="Netherlands",
            latitude=52.3731,
            longitude=4.8932,
            star_rating=4
        )

        # Add both records to the session
        db.add_all([traveller, hotel])

        # Send pending inserts to PostgreSQL
        # This also makes the generated hotel ID available
        db.flush()

        # Create two room types belonging to this hotel
        standard_room = RoomType(
            hotel_id=hotel.id,
            name="Standard Double",
            max_guests=2,
            base_price=120.00
        )

        family_room = RoomType(
            hotel_id=hotel.id,
            name="Family Room",
            max_guests=4,
            base_price=180.00
        )

        db.add_all([standard_room, family_room])

        # Permanently save the changes
        db.commit()

        print("Sample data inserted successfully!")
        print(f"Traveller ID: {traveller.id}")
        print(f"Hotel ID: {hotel.id}")
        print(f"Standard Room ID: {standard_room.id}")
        print(f"Family Room ID: {family_room.id}")


if __name__ == "__main__":
    seed_database()
