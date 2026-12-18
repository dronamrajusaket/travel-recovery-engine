
from datetime import date
from decimal import Decimal
import pytest
from sqlalchemy import select

from backend.models import (
    Hotel,
    RoomType,
    RoomInventory,
    RecoveryAttempt,
    RecoveryTargetRoom,
    RecoveryOption,
    RecoveryOptionRoom,
)
from backend.services.option_service import generate_recovery_options


def create_candidate_setup(db_session, recovery_data):
    data = recovery_data()

    attempt = RecoveryAttempt(
        disruption_id=data["disruption"].id,
        recovery_scope="ENTIRE_BOOKING",
        status="PENDING",
    )
    db_session.add(attempt)
    db_session.flush()

    for booking_room in data["booking_rooms"]:
        db_session.add(
            RecoveryTargetRoom(
                recovery_attempt_id=attempt.id,
                booking_room_id=booking_room.id,
            )
        )

    hotel = Hotel(
        name="Alternative Hotel",
        address="10 Example Street",
        city="Amsterdam",
        country="Netherlands",
        star_rating=4,
    )
    db_session.add(hotel)
    db_session.flush()

    room_type = RoomType(
        hotel_id=hotel.id,
        name="Alternative Double",
        max_guests=2,
        base_price=140.0,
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

    return attempt, hotel, room_type


def test_generates_and_persists_recovery_option(
    db_session, recovery_data
):
    attempt, hotel, room_type = create_candidate_setup(
        db_session, recovery_data
    )

    options = generate_recovery_options(
        db=db_session,
        recovery_attempt_id=attempt.id,
    )

    assert len(options) == 1

    option = db_session.scalar(
        select(RecoveryOption).where(
            RecoveryOption.recovery_attempt_id == attempt.id
        )
    )

    assert option is not None
    assert option.status == "PROPOSED"
    assert option.total_price == Decimal("840.00")

    option_room = db_session.scalar(
        select(RecoveryOptionRoom).where(
            RecoveryOptionRoom.recovery_option_id == option.id
        )
    )

    assert option_room is not None
    assert option_room.room_type_id == room_type.id
    assert option_room.room_count == 2
    assert option_room.total_guest_count == 4


def test_returns_no_options_when_no_candidates_exist(
    db_session, recovery_data
):
    attempt, _, _ = create_candidate_setup(
        db_session, recovery_data
    )

    # Remove the alternative inventory so no candidate is feasible.
    db_session.query(RoomInventory).delete()
    db_session.flush()

    options = generate_recovery_options(
        db=db_session,
        recovery_attempt_id=attempt.id,
    )

    assert options == []

    persisted_options = db_session.scalars(
        select(RecoveryOption).where(
            RecoveryOption.recovery_attempt_id == attempt.id
        )
    ).all()

    assert persisted_options == []


def test_rejects_duplicate_option_generation(
    db_session, recovery_data
):
    attempt, _, _ = create_candidate_setup(
        db_session, recovery_data
    )

    existing_option = RecoveryOption(
        recovery_attempt_id=attempt.id,
        total_price=Decimal("840.00"),
        status="PROPOSED",
    )
    db_session.add(existing_option)
    db_session.commit()

    with pytest.raises(
        ValueError,
        match="Recovery options already exist",
    ):
        generate_recovery_options(
            db=db_session,
            recovery_attempt_id=attempt.id,
        )

    persisted_options = db_session.scalars(
        select(RecoveryOption).where(
            RecoveryOption.recovery_attempt_id == attempt.id
        )
    ).all()

    assert len(persisted_options) == 1
    assert persisted_options[0].id == existing_option.id


def test_rolls_back_all_options_if_generation_fails(
    db_session, recovery_data, monkeypatch
):
    attempt, _, _ = create_candidate_setup(
        db_session, recovery_data
    )

    # Add a second feasible alternative.
    second_hotel = Hotel(
        name="Second Alternative Hotel",
        address="20 Example Street",
        city="Amsterdam",
        country="Netherlands",
        star_rating=4,
    )
    db_session.add(second_hotel)
    db_session.flush()

    second_room_type = RoomType(
        hotel_id=second_hotel.id,
        name="Second Double",
        max_guests=2,
        base_price=160.0,
    )
    db_session.add(second_room_type)
    db_session.flush()

    for inventory_date in [
        date(2026, 12, 10),
        date(2026, 12, 11),
        date(2026, 12, 12),
    ]:
        db_session.add(
            RoomInventory(
                room_type_id=second_room_type.id,
                inventory_date=inventory_date,
                total_units=5,
                reserved_units=0,
            )
        )

    db_session.flush()

    # Simulate a database failure while processing the second option.
    original_flush = db_session.flush
    flush_calls = 0

    def failing_flush(*args, **kwargs):
        nonlocal flush_calls
        flush_calls += 1

        if flush_calls == 2:
            raise RuntimeError("Simulated database failure")

        return original_flush(*args, **kwargs)

    monkeypatch.setattr(db_session, "flush", failing_flush)

    with pytest.raises(RuntimeError, match="Simulated database failure"):
        generate_recovery_options(
            db=db_session,
            recovery_attempt_id=attempt.id,
        )

    # Neither option should remain after the rollback.
    persisted_options = db_session.scalars(
        select(RecoveryOption).where(
            RecoveryOption.recovery_attempt_id == attempt.id
        )
    ).all()

    assert persisted_options == []

    persisted_rooms = db_session.scalars(
        select(RecoveryOptionRoom)
    ).all()

    assert persisted_rooms == []
