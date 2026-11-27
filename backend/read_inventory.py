from sqlalchemy import select

from backend.database import SessionLocal
from backend.models import RoomInventory, RoomType


def read_inventory():
    with SessionLocal() as db:
        statement = (
            select(RoomInventory, RoomType)
            .join(
                RoomType,
                RoomInventory.room_type_id == RoomType.id
            )
            .order_by(
                RoomType.name,
                RoomInventory.inventory_date
            )
        )

        results = db.execute(statement).all()

        for inventory, room_type in results:
            available = inventory.total_units - inventory.reserved_units

            print(
                f"{room_type.name} | "
                f"{inventory.inventory_date} | "
                f"Total: {inventory.total_units} | "
                f"Reserved: {inventory.reserved_units} | "
                f"Available: {available}"
            )


if __name__ == "__main__":
    read_inventory()