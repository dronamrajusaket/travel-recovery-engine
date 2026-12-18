
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import (
    Booking,
    BookingRoom,
    Disruption,
    RecoveryAttempt,
    RecoveryOption,
    RecoveryOptionRoom,
    RecoveryTargetRoom,
)
from backend.services.candidate_service import find_recovery_candidates


def generate_recovery_options(
    db: Session,
    recovery_attempt_id: UUID,
) -> list[RecoveryOption]:
    """Discover and persist feasible recovery options."""

    try:
        # 1. Load and validate the recovery attempt.
        attempt = db.get(RecoveryAttempt, recovery_attempt_id)

        if attempt is None:
            raise ValueError("Recovery attempt not found.")

        # 2. Prevent duplicate option generation.
        existing_options = db.scalars(
            select(RecoveryOption).where(
                RecoveryOption.recovery_attempt_id == attempt.id
            )
        ).all()

        if existing_options:
            raise ValueError("Recovery options already exist for this attempt.")

        # 3. Discover feasible alternatives.
        candidates = find_recovery_candidates(
            db=db,
            recovery_attempt_id=attempt.id,
        )

        if not candidates:
            return []

        # 4. Load the booking and target rooms to calculate pricing.
        disruption = db.get(Disruption, attempt.disruption_id)

        if disruption is None:
            raise ValueError("Disruption not found.")

        booking = db.get(Booking, disruption.booking_id)

        if booking is None:
            raise ValueError("Booking not found.")

        target_records = db.scalars(
            select(RecoveryTargetRoom).where(
                RecoveryTargetRoom.recovery_attempt_id == attempt.id
            )
        ).all()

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

        rooms_required = len(target_rooms)
        total_guest_count = sum(
            room.guest_count for room in target_rooms
        )
        number_of_nights = (booking.check_out - booking.check_in).days

        # 5. Persist each candidate as a recovery option.
        generated_options = []

        for candidate in candidates:
            nightly_price = Decimal(str(candidate["base_price"]))

            total_price = (
                nightly_price
                * rooms_required
                * number_of_nights
            )

            option = RecoveryOption(
                recovery_attempt_id=attempt.id,
                total_price=total_price,
                status="PROPOSED",
            )

            db.add(option)
            db.flush()

            option_room = RecoveryOptionRoom(
                recovery_option_id=option.id,
                room_type_id=candidate["room_type_id"],
                room_count=rooms_required,
                total_guest_count=total_guest_count,
            )

            db.add(option_room)
            generated_options.append(option)

        # 6. Commit all generated options together.
        db.commit()

        return generated_options

    except Exception:
        db.rollback()
        raise
