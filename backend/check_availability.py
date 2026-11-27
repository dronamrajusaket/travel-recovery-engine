
from datetime import date, timedelta

from sqlalchemy import select

from backend.database import SessionLocal
from backend.models import RoomInventory, RoomType


def check_availability(
    room_type_name: str,
    check_in: date,
    check_out: date,
    rooms_required: int = 1
) -> bool:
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

        current_date = check_in
        stay_available = True

        while current_date < check_out:
            inventory = db.scalar(
                select(RoomInventory).where(
                    RoomInventory.room_type_id == room_type.id,
                    RoomInventory.inventory_date == current_date
                )
            )

            if inventory is None:
                stay_available = False
            else:
                available = (
                    inventory.total_units - inventory.reserved_units
                )

                if available < rooms_required:
                    stay_available = False

            current_date += timedelta(days=1)

        return stay_available


if __name__ == "__main__":
    result = check_availability(
        room_type_name="Standard Double",
        check_in=date(2026, 12, 10),
        check_out=date(2026, 12, 13),
        rooms_required=1
    )

    print("AVAILABLE" if result else "NOT AVAILABLE")
