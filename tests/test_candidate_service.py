from datetime import date
from uuid import uuid4
import pytest

from backend.models import (
    Hotel,
    RoomType,
    RoomInventory,
    RecoveryAttempt,
    RecoveryTargetRoom,
)
from backend.services.candidate_service import find_recovery_candidates

def test_finds_available_alternative_hotel(db_session, recovery_data):
    # Get the existing booking and disruption from the fixture.
    data = recovery_data()
    disruption = data["disruption"]
    booking_rooms = data["booking_rooms"]

    # Create a recovery attempt for this disruption.
    attempt = RecoveryAttempt(
        disruption_id=disruption.id,
        recovery_scope="ENTIRE_BOOKING",
        status="PENDING",
    )

    db_session.add(attempt)
    db_session.flush()

    # Both rooms in the booking need replacement.
    for booking_room in booking_rooms:
        target = RecoveryTargetRoom(
            recovery_attempt_id=attempt.id,
            booking_room_id=booking_room.id,
        )
        db_session.add(target)

    db_session.flush()

    # Create an alternative hotel.
    alternative_hotel = Hotel(
        name="Alternative Hotel",
        address="10 Example Street",
        city="Amsterdam",
        country="Netherlands",
        latitude=52.3702,
        longitude=4.8952,
        star_rating=4,
    )

    db_session.add(alternative_hotel)
    db_session.flush()

    # Create a suitable room type for the two target rooms.
    alternative_room_type = RoomType(
        hotel_id=alternative_hotel.id,
        name="Alternative Double",
        max_guests=2,
        base_price=140.0,
    )

    db_session.add(alternative_room_type)
    db_session.flush()

    # Add inventory for all three nights of the booking.
    for inventory_date in [
        date(2026, 12, 10),
        date(2026, 12, 11),
        date(2026, 12, 12),
    ]:
        inventory = RoomInventory(
            room_type_id=alternative_room_type.id,
            inventory_date=inventory_date,
            total_units=5,
            reserved_units=0,
        )
        db_session.add(inventory)

    db_session.flush()

    # Discover feasible recovery candidates.
    candidates = find_recovery_candidates(
        db=db_session,
        recovery_attempt_id=attempt.id,
    )

    # The alternative hotel should be returned.
    assert len(candidates) == 1
    assert candidates[0]["hotel_id"] == alternative_hotel.id
    assert candidates[0]["room_type_id"] == alternative_room_type.id

    # The original hotel must not be offered as an alternative.
    assert candidates[0]["hotel_id"] != data["hotel"].id

def test_excludes_hotel_with_insufficient_inventory(db_session, recovery_data):
    data = recovery_data()
    disruption = data["disruption"]
    booking_rooms = data["booking_rooms"]

    attempt = RecoveryAttempt(
        disruption_id=disruption.id,
        recovery_scope="ENTIRE_BOOKING",
        status="PENDING",
    )
    db_session.add(attempt)
    db_session.flush()

    for booking_room in booking_rooms:
        db_session.add(
            RecoveryTargetRoom(
                recovery_attempt_id=attempt.id,
                booking_room_id=booking_room.id,
            )
        )

    alternative_hotel = Hotel(
        name="Limited Availability Hotel",
        address="20 Example Street",
        city="Amsterdam",
        country="Netherlands",
        star_rating=4,
    )
    db_session.add(alternative_hotel)
    db_session.flush()

    room_type = RoomType(
        hotel_id=alternative_hotel.id,
        name="Alternative Double",
        max_guests=2,
        base_price=140.0,
    )
    db_session.add(room_type)
    db_session.flush()

    # Two rooms are available on the first two nights,
    # but only one room is available on the final night.
    for inventory_date, total_units in [
        (date(2026, 12, 10), 5),
        (date(2026, 12, 11), 5),
        (date(2026, 12, 12), 1),
    ]:
        db_session.add(
            RoomInventory(
                room_type_id=room_type.id,
                inventory_date=inventory_date,
                total_units=total_units,
                reserved_units=0,
            )
        )

    db_session.flush()

    candidates = find_recovery_candidates(
        db=db_session,
        recovery_attempt_id=attempt.id,
    )

    assert candidates == []

def test_excludes_room_type_with_insufficient_capacity(db_session, recovery_data):
    data = recovery_data()
    disruption = data["disruption"]
    booking_rooms = data["booking_rooms"]

    attempt = RecoveryAttempt(
        disruption_id=disruption.id,
        recovery_scope="ENTIRE_BOOKING",
        status="PENDING",
    )
    db_session.add(attempt)
    db_session.flush()

    for booking_room in booking_rooms:
        db_session.add(
            RecoveryTargetRoom(
                recovery_attempt_id=attempt.id,
                booking_room_id=booking_room.id,
            )
        )

    alternative_hotel = Hotel(
        name="Small Room Hotel",
        address="30 Example Street",
        city="Amsterdam",
        country="Netherlands",
        star_rating=3,
    )
    db_session.add(alternative_hotel)
    db_session.flush()

    # Each target room has two guests, but this room fits only one.
    room_type = RoomType(
        hotel_id=alternative_hotel.id,
        name="Single Room",
        max_guests=1,
        base_price=90.0,
    )
    db_session.add(room_type)
    db_session.flush()

    for inventory_date in [
        date(2026, 12, 10),
        date(2026, 12, 11),
        date(2026, 12, 12),
    ]:
        db_session.add(
            RoomInventory(
                room_type_id=room_type.id,
                inventory_date=inventory_date,
                total_units=5,
                reserved_units=0,
            )
        )

    db_session.flush()

    candidates = find_recovery_candidates(
        db=db_session,
        recovery_attempt_id=attempt.id,
    )

    assert candidates == []

def test_excludes_room_type_with_missing_inventory(db_session, recovery_data):
    data = recovery_data()
    disruption = data["disruption"]
    booking_rooms = data["booking_rooms"]

    attempt = RecoveryAttempt(
        disruption_id=disruption.id,
        recovery_scope="ENTIRE_BOOKING",
        status="PENDING",
    )
    db_session.add(attempt)
    db_session.flush()

    for booking_room in booking_rooms:
        db_session.add(
            RecoveryTargetRoom(
                recovery_attempt_id=attempt.id,
                booking_room_id=booking_room.id,
            )
        )

    alternative_hotel = Hotel(
        name="Incomplete Inventory Hotel",
        address="40 Example Street",
        city="Amsterdam",
        country="Netherlands",
        star_rating=4,
    )
    db_session.add(alternative_hotel)
    db_session.flush()

    room_type = RoomType(
        hotel_id=alternative_hotel.id,
        name="Alternative Double",
        max_guests=2,
        base_price=140.0,
    )
    db_session.add(room_type)
    db_session.flush()

    # Deliberately omit inventory for December 12.
    for inventory_date in [
        date(2026, 12, 10),
        date(2026, 12, 11),
    ]:
        db_session.add(
            RoomInventory(
                room_type_id=room_type.id,
                inventory_date=inventory_date,
                total_units=5,
                reserved_units=0,
            )
        )

    db_session.flush()

    candidates = find_recovery_candidates(
        db=db_session,
        recovery_attempt_id=attempt.id,
    )

    assert candidates == []

def test_raises_error_for_nonexistent_recovery_attempt(db_session):
    with pytest.raises(ValueError, match="Recovery attempt not found"):
        find_recovery_candidates(
            db=db_session,
            recovery_attempt_id=uuid4(),
        )