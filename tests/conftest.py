
import os
from datetime import date
from decimal import Decimal

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session

from backend.database import Base
from backend.models import (
    Booking,
    BookingRoom,
    Disruption,
    DisruptionRoom,
    Hotel,
    RoomType,
    Traveller,
)


load_dotenv()


@pytest.fixture(scope="session")
def test_engine():
    test_database_url = URL.create(
        drivername="postgresql+pg8000",
        username="travel_admin",
        password=os.environ["DB_PASSWORD"],
        host="localhost",
        port=5432,
        database="travel_recovery_test",
    )

    engine = create_engine(
        test_database_url,
        pool_pre_ping=True,
    )

    yield engine

    engine.dispose()


@pytest.fixture
def db_session(test_engine):
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    with Session(test_engine) as session:
        yield session

    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def recovery_data(db_session):
    def create_data(
        disruption_scope="FULL_BOOKING",
        allow_split=False,
        affected_room_indices=(0,),
    ):
        # 1. Create a traveller.
        traveller = Traveller(
            name="Test Traveller",
            email="test@example.com",
        )
        db_session.add(traveller)
        db_session.flush()

        # 2. Create a hotel.
        hotel = Hotel(
            name="Test Hotel",
            address="Test Street 1",
            city="Enschede",
            country="Netherlands",
            star_rating=4,
        )
        db_session.add(hotel)
        db_session.flush()

        # 3. Create a room type.
        room_type = RoomType(
            hotel_id=hotel.id,
            name="Standard Double",
            max_guests=2,
            base_price=120.0,
        )
        db_session.add(room_type)
        db_session.flush()

        # 4. Create a booking.
        booking = Booking(
            traveller_id=traveller.id,
            hotel_id=hotel.id,
            check_in=date(2026, 12, 10),
            check_out=date(2026, 12, 13),
            status="CONFIRMED",
            total_price=Decimal("240.00"),
            allow_split_accommodation=allow_split,
        )
        db_session.add(booking)
        db_session.flush()

        # 5. Create two room allocations.
        booking_rooms = [
            BookingRoom(
                booking_id=booking.id,
                hotel_id=hotel.id,
                room_type_id=room_type.id,
                guest_count=2,
            )
            for _ in range(2)
        ]

        db_session.add_all(booking_rooms)
        db_session.flush()

        # 6. Create a disruption.
        disruption = Disruption(
            booking_id=booking.id,
            disruption_type="PROPERTY_UNAVAILABLE",
            scope=disruption_scope,
            description="Test property disruption",
            status="OPEN",
        )
        db_session.add(disruption)
        db_session.flush()

        # 7. Link the affected booking rooms.
        affected_rooms = [
            DisruptionRoom(
                disruption_id=disruption.id,
                booking_room_id=booking_rooms[index].id,
            )
            for index in affected_room_indices
        ]

        db_session.add_all(affected_rooms)
        db_session.flush()

        return {
            "traveller": traveller,
            "hotel": hotel,
            "room_type": room_type,
            "booking": booking,
            "booking_rooms": booking_rooms,
            "disruption": disruption,
            "affected_rooms": affected_rooms,
        }

    return create_data
