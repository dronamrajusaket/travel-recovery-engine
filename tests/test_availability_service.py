
from datetime import date
from uuid import uuid4

import pytest

from backend.check_availability import check_room_type_availability
from backend.models import RoomInventory


def add_inventory(db_session, room_type_id, available_units=2):
    for day in range(10, 13):
        db_session.add(
            RoomInventory(
                room_type_id=room_type_id,
                inventory_date=date(2026, 12, day),
                total_units=available_units,
                reserved_units=0,
            )
        )

    db_session.flush()


def test_room_type_available_for_entire_stay(
    db_session, recovery_data
):
    data = recovery_data()
    add_inventory(db_session, data["room_type"].id)

    result = check_room_type_availability(
        db_session,
        data["room_type"].id,
        date(2026, 12, 10),
        date(2026, 12, 13),
        1,
    )

    assert result is True


def test_room_type_unavailable_when_one_night_has_insufficient_inventory(
    db_session, recovery_data
):
    data = recovery_data()
    add_inventory(db_session, data["room_type"].id)

    # Reduce availability on the second night to zero.
    inventory = db_session.query(RoomInventory).filter_by(
        room_type_id=data["room_type"].id,
        inventory_date=date(2026, 12, 11),
    ).one()

    inventory.reserved_units = inventory.total_units
    db_session.flush()

    result = check_room_type_availability(
        db_session,
        data["room_type"].id,
        date(2026, 12, 10),
        date(2026, 12, 13),
        1,
    )

    assert result is False


def test_room_type_unavailable_when_inventory_record_is_missing(
    db_session, recovery_data
):
    data = recovery_data()

    # Only add inventory for two of the three nights.
    for day in (10, 11):
        db_session.add(
            RoomInventory(
                room_type_id=data["room_type"].id,
                inventory_date=date(2026, 12, day),
                total_units=2,
                reserved_units=0,
            )
        )

    db_session.flush()

    result = check_room_type_availability(
        db_session,
        data["room_type"].id,
        date(2026, 12, 10),
        date(2026, 12, 13),
        1,
    )

    assert result is False


def test_nonexistent_room_type_returns_false(db_session):
    result = check_room_type_availability(
        db_session,
        uuid4(),
        date(2026, 12, 10),
        date(2026, 12, 13),
        1,
    )

    assert result is False


def test_invalid_dates_raise_error(db_session, recovery_data):
    data = recovery_data()

    with pytest.raises(ValueError):
        check_room_type_availability(
            db_session,
            data["room_type"].id,
            date(2026, 12, 13),
            date(2026, 12, 10),
            1,
        )
