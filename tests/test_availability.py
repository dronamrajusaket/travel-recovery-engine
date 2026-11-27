
from datetime import date

import pytest

from backend.check_availability import check_availability


def test_standard_room_unavailable_for_entire_stay():
    result = check_availability(
        "Standard Double",
        date(2026, 12, 10),
        date(2026, 12, 13),
        1
    )

    assert result is False


def test_family_room_available_for_entire_stay():
    result = check_availability(
        "Family Room",
        date(2026, 12, 10),
        date(2026, 12, 13),
        1
    )

    assert result is True


def test_family_room_unavailable_when_two_required():
    result = check_availability(
        "Family Room",
        date(2026, 12, 10),
        date(2026, 12, 13),
        2
    )

    assert result is False


def test_missing_room_type_returns_false():
    result = check_availability(
        "Nonexistent Room",
        date(2026, 12, 10),
        date(2026, 12, 13),
        1
    )

    assert result is False


def test_invalid_dates_raise_error():
    with pytest.raises(ValueError):
        check_availability(
            "Family Room",
            date(2026, 12, 13),
            date(2026, 12, 10),
            1
        )
