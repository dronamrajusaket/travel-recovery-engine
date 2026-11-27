from datetime import date

from backend.database import SessionLocal
from backend.models import RoomType, RoomInventory


def seed_inventory():
    with SessionLocal() as db:
        standard_room = db.query(RoomType).filter(
            RoomType.name == "Standard Double"
        ).first()

        family_room = db.query(RoomType).filter(
            RoomType.name == "Family Room"
        ).first()

        if standard_room is None or family_room is None:
            print("Room types not found. Seed hotel data first.")
            return

        inventory_records = [
            RoomInventory(
                room_type_id=standard_room.id,
                inventory_date=date(2026, 12, 10),
                total_units=2,
                reserved_units=0
            ),
            RoomInventory(
                room_type_id=standard_room.id,
                inventory_date=date(2026, 12, 11),
                total_units=2,
                reserved_units=1
            ),
            RoomInventory(
                room_type_id=standard_room.id,
                inventory_date=date(2026, 12, 12),
                total_units=2,
                reserved_units=2
            ),
            RoomInventory(
                room_type_id=family_room.id,
                inventory_date=date(2026, 12, 10),
                total_units=1,
                reserved_units=0
            ),
            RoomInventory(
                room_type_id=family_room.id,
                inventory_date=date(2026, 12, 11),
                total_units=1,
                reserved_units=0
            ),
            RoomInventory(
                room_type_id=family_room.id,
                inventory_date=date(2026, 12, 12),
                total_units=1,
                reserved_units=0
            )
        ]

        db.add_all(inventory_records)
        db.commit()

        print("Sample room inventory inserted successfully!")


if __name__ == "__main__":
    seed_inventory()