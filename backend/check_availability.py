
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database import SessionLocal
from backend.models import RoomInventory, RoomType


def check_room_type_availability(
    db: Session,
    room_type_id,
    check_in: date,
    check_out: date,
    rooms_required: int = 1,
) -> bool:
    """Check whether a room type has enough inventory for the full stay."""

    if check_in >= check_out or rooms_required <= 0:
        raise ValueError("Invalid stay dates or room quantity.")

    room_type = db.get(RoomType, room_type_id)

    if room_type is None:
        return False

    inventory_records = db.scalars(
        select(RoomInventory).where(
            RoomInventory.room_type_id == room_type_id,
            RoomInventory.inventory_date >= check_in,
            RoomInventory.inventory_date < check_out,
        )
    ).all()

    # Every night must have an inventory record.
    number_of_nights = (check_out - check_in).days

    if len(inventory_records) != number_of_nights:
        return False

    # Every night must have enough available rooms.
    for inventory in inventory_records:
        available = inventory.total_units - inventory.reserved_units

        if available < rooms_required:
            return False

    return True


def check_availability(
    room_type_name: str,
    check_in: date,
    check_out: date,
    rooms_required: int = 1,
) -> bool:
    """Convenience wrapper for checking availability by room type name."""

    if check_in >= check_out or rooms_required <= 0:
        raise ValueError("Invalid stay dates or room quantity.")

    with SessionLocal() as db:
        room_type = db.scalar(
            select(RoomType).where(
                RoomType.name == room_type_name
            )
        )

        if room_type is None:
            return False

        return check_room_type_availability(
            db=db,
            room_type_id=room_type.id,
            check_in=check_in,
            check_out=check_out,
            rooms_required=rooms_required,
        )


if __name__ == "__main__":
    result = check_availability(
        room_type_name="Standard Double",
        check_in=date(2026, 12, 10),
        check_out=date(2026, 12, 13),
        rooms_required=1,
    )

    print("AVAILABLE" if result else "NOT AVAILABLE")
