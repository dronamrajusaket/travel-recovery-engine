from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.check_availability import check_room_type_availability
from backend.models import (
    Booking,
    BookingRoom,
    Disruption,
    Hotel,
    RecoveryAttempt,
    RecoveryTargetRoom,
    RoomType,
)

def find_recovery_candidates(
    db: Session,
    recovery_attempt_id: UUID,
) -> list[dict]:
    """Find feasible alternative room types for a recovery attempt."""

    # 1. Load the recovery attempt.
    attempt = db.get(RecoveryAttempt, recovery_attempt_id)

    if attempt is None:
        raise ValueError("Recovery attempt not found.")

    # 2. Load the disruption and original booking.
    disruption = db.get(Disruption, attempt.disruption_id)

    if disruption is None:
        raise ValueError("Disruption not found.")

    booking = db.get(Booking, disruption.booking_id)

    if booking is None:
        raise ValueError("Booking not found.")

    # 3. Load all rooms targeted by this recovery attempt.
    target_records = db.scalars(
        select(RecoveryTargetRoom).where(
            RecoveryTargetRoom.recovery_attempt_id == attempt.id
        )
    ).all()

    if not target_records:
        return []

    target_room_ids = [
        target.booking_room_id for target in target_records
    ]

    target_rooms = db.scalars(
        select(BookingRoom).where(
            BookingRoom.id.in_(target_room_ids)
        )
    ).all()

    if len(target_rooms) != len(target_room_ids):
        raise ValueError("One or more target rooms could not be found.")

    # 4. Determine the largest guest count in any target room.
    max_guest_count = max(
        room.guest_count for room in target_rooms
    )

    rooms_required = len(target_rooms)

    # 5. Find room types at hotels other than the original hotel.
    alternative_room_types = db.execute(
        select(RoomType, Hotel)
        .join(Hotel, RoomType.hotel_id == Hotel.id)
        .where(
            RoomType.hotel_id != booking.hotel_id,
            RoomType.max_guests >= max_guest_count,
        )
    ).all()

    candidates = []

    # 6. Check full-stay availability for every suitable room type.
    for room_type, hotel in alternative_room_types:
        available = check_room_type_availability(
            db=db,
            room_type_id=room_type.id,
            check_in=booking.check_in,
            check_out=booking.check_out,
            rooms_required=rooms_required,
        )

        if not available:
            continue

        candidates.append(
            {
                "hotel_id": hotel.id,
                "hotel_name": hotel.name,
                "room_type_id": room_type.id,
                "room_type_name": room_type.name,
                "max_guests": room_type.max_guests,
                "rooms_required": rooms_required,
                "base_price": room_type.base_price,
            }
        )

    return candidates