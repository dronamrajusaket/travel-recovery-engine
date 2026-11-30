
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import (
    Booking,
    BookingRoom,
    Disruption,
    DisruptionRoom,
    RecoveryAttempt,
    RecoveryTargetRoom,
)


def start_recovery(db: Session, disruption_id):
    try:
        # 1. Lock and retrieve the disruption.
        disruption = db.scalar(
            select(Disruption)
            .where(Disruption.id == disruption_id)
            .with_for_update()
        )

        if disruption is None:
            raise ValueError("Disruption not found")

        # 2. Only OPEN disruptions can start recovery.
        if disruption.status != "OPEN":
            raise ValueError(
                f"Disruption cannot start recovery from status: {disruption.status}"
            )

        # 3. Prevent another active attempt.
        active_attempt = db.scalar(
            select(RecoveryAttempt).where(
                RecoveryAttempt.disruption_id == disruption.id,
                RecoveryAttempt.status.in_(["PENDING", "RUNNING"]),
            )
        )

        if active_attempt is not None:
            raise ValueError("An active recovery attempt already exists")

        # 4. Retrieve all rooms belonging to the booking.
        booking_rooms = db.scalars(
            select(BookingRoom).where(
                BookingRoom.booking_id == disruption.booking_id
            )
        ).all()

        if not booking_rooms:
            raise ValueError("Booking has no room allocations")

        # 5. Retrieve the booking and its group-splitting preference.
        booking = db.get(Booking, disruption.booking_id)

        if booking is None:
            raise ValueError("Associated booking not found")

        # 6. Determine which rooms need recovery.
        if (
            disruption.scope == "FULL_BOOKING"
            or not booking.allow_split_accommodation
        ):
            target_rooms = booking_rooms
        else:
            affected_rooms = db.execute(
                select(DisruptionRoom, BookingRoom)
                .join(
                    BookingRoom,
                    DisruptionRoom.booking_room_id == BookingRoom.id,
                )
                .where(DisruptionRoom.disruption_id == disruption.id)
            ).all()

            if not affected_rooms:
                raise ValueError("Partial disruption has no affected rooms")

            if any(
                room.booking_id != disruption.booking_id
                for _, room in affected_rooms
            ):
                raise ValueError(
                    "Disruption contains a room from another booking"
                )

            target_rooms = [room for _, room in affected_rooms]

        # 7. Determine the effective recovery scope.
        recovery_scope = (
            "ENTIRE_BOOKING"
            if len(target_rooms) == len(booking_rooms)
            else "AFFECTED_ROOMS_ONLY"
        )

        # 8. Create the recovery attempt.
        attempt = RecoveryAttempt(
            disruption_id=disruption.id,
            recovery_scope=recovery_scope,
            status="PENDING",
        )

        db.add(attempt)
        db.flush()

        # 9. Create target-room records.
        target_records = [
            RecoveryTargetRoom(
                recovery_attempt_id=attempt.id,
                booking_room_id=room.id,
            )
            for room in target_rooms
        ]

        db.add_all(target_records)

        # 10. Update the disruption status.
        disruption.status = "RECOVERING"

        # 11. Commit all changes together.
        db.commit()
        db.refresh(attempt)

        return attempt

    except Exception:
        db.rollback()
        raise
