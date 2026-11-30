import pytest
from backend.models import RecoveryAttempt
from sqlalchemy import select
from uuid import uuid4
from backend.models import RecoveryTargetRoom
from backend.services.recovery_service import start_recovery


def test_full_booking_recovery_targets_all_rooms(db_session, recovery_data):
    # Arrange: create a full-booking disruption.
    data = recovery_data(
        disruption_scope="FULL_BOOKING",
        allow_split=False,
    )

    # Act: start recovery.
    attempt = start_recovery(
        db_session,
        data["disruption"].id,
    )

    # Assert: recovery attempt was created correctly.
    assert attempt.status == "PENDING"
    assert attempt.recovery_scope == "ENTIRE_BOOKING"

    # Assert: every booking room is targeted.
    target_rooms = db_session.scalars(
        select(RecoveryTargetRoom).where(
            RecoveryTargetRoom.recovery_attempt_id == attempt.id
        )
    ).all()

    assert len(target_rooms) == len(data["booking_rooms"])

    targeted_room_ids = {room.booking_room_id for room in target_rooms}
    expected_room_ids = {room.id for room in data["booking_rooms"]}

    assert targeted_room_ids == expected_room_ids

    # Assert: disruption status changed.
    db_session.refresh(data["disruption"])
    assert data["disruption"].status == "RECOVERING"


def test_partial_recovery_targets_only_affected_rooms_when_splitting_allowed(
    db_session, recovery_data
):
    # Arrange
    data = recovery_data(
        disruption_scope="PARTIAL_BOOKING",
        allow_split=True,
        affected_room_indices=(0,),
    )

    # Act
    attempt = start_recovery(
        db_session,
        data["disruption"].id,
    )

    # Assert
    assert attempt.recovery_scope == "AFFECTED_ROOMS_ONLY"

    target_rooms = db_session.scalars(
        select(RecoveryTargetRoom).where(
            RecoveryTargetRoom.recovery_attempt_id == attempt.id
        )
    ).all()

    targeted_room_ids = {room.booking_room_id for room in target_rooms}
    expected_room_ids = {data["booking_rooms"][0].id}

    assert targeted_room_ids == expected_room_ids
    assert len(target_rooms) == 1


def test_partial_recovery_targets_all_rooms_when_splitting_not_allowed(
    db_session, recovery_data
):
    # Arrange
    data = recovery_data(
        disruption_scope="PARTIAL_BOOKING",
        allow_split=False,
        affected_room_indices=(0,),
    )

    # Act
    attempt = start_recovery(
        db_session,
        data["disruption"].id,
    )

    # Assert
    assert attempt.recovery_scope == "ENTIRE_BOOKING"

    target_rooms = db_session.scalars(
        select(RecoveryTargetRoom).where(
            RecoveryTargetRoom.recovery_attempt_id == attempt.id
        )
    ).all()

    targeted_room_ids = {room.booking_room_id for room in target_rooms}
    expected_room_ids = {room.id for room in data["booking_rooms"]}

    assert targeted_room_ids == expected_room_ids
    assert len(target_rooms) == 2




def test_recovery_rejects_disruption_that_is_not_open(
    db_session, recovery_data
):
    # Arrange
    data = recovery_data()
    data["disruption"].status = "RECOVERING"
    db_session.flush()

    # Act and assert
    with pytest.raises(ValueError, match="Disruption cannot start recovery"):
        start_recovery(
            db_session,
            data["disruption"].id,
        )

    # No new recovery attempt should be created.
    from backend.models import RecoveryAttempt

    attempts = db_session.scalars(
        select(RecoveryAttempt)
    ).all()

    assert len(attempts) == 0


def test_recovery_rejects_existing_active_attempt(db_session, recovery_data):
    # Arrange
    data = recovery_data()

    existing_attempt = RecoveryAttempt(
        disruption_id=data["disruption"].id,
        recovery_scope="ENTIRE_BOOKING",
        status="PENDING",
    )
    db_session.add(existing_attempt)
    db_session.commit()

    # Act and assert
    with pytest.raises(
        ValueError,
        match="An active recovery attempt already exists",
    ):
        start_recovery(
            db_session,
            data["disruption"].id,
        )

    # The existing attempt should remain the only attempt.
    attempts = db_session.scalars(
        select(RecoveryAttempt)
    ).all()

    assert len(attempts) == 1


def test_recovery_rejects_missing_disruption(db_session):
    missing_disruption_id = uuid4()

    with pytest.raises(ValueError, match="Disruption not found"):
        start_recovery(db_session, missing_disruption_id)

    attempts = db_session.scalars(
        select(RecoveryAttempt)
    ).all()

    assert len(attempts) == 0


def test_partial_recovery_rejects_missing_affected_rooms(
    db_session, recovery_data
):
    # Arrange: create a partial disruption with no affected rooms.
    data = recovery_data(
        disruption_scope="PARTIAL_BOOKING",
        allow_split=True,
        affected_room_indices=(),
    )

    # Act and assert.
    with pytest.raises(
        ValueError,
        match="Partial disruption has no affected rooms",
    ):
        start_recovery(
            db_session,
            data["disruption"].id,
        )

    attempts = db_session.scalars(
        select(RecoveryAttempt)
    ).all()

    assert len(attempts) == 0
