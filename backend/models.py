
import uuid
from datetime import date,datetime

from sqlalchemy import DateTime, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Numeric,
    String,
    Uuid,
    UniqueConstraint,
    func
)
from backend.database import Base
from decimal import Decimal


class Traveller(Base):
    __tablename__ = "travellers"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

class Hotel(Base):
    __tablename__ = "hotels"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    address: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    city: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    country: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    latitude: Mapped[float | None] = mapped_column(nullable=True)
    longitude: Mapped[float | None] = mapped_column(nullable=True)

    star_rating: Mapped[int | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

class RoomType(Base):
    __tablename__ = "room_types"

    __table_args__ = (
        UniqueConstraint("id", "hotel_id", name="uq_room_type_id_hotel"),
    )
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    hotel_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("hotels.id"),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    max_guests: Mapped[int] = mapped_column(
        nullable=False
    )

    base_price: Mapped[float] = mapped_column(
        nullable=False
    )
class RoomInventory(Base):
    __tablename__ = "room_inventory"

    __table_args__ = (
        UniqueConstraint(
            "room_type_id",
            "inventory_date",
            name="uq_room_inventory_date"
        ),
        CheckConstraint(
            "total_units >= 0",
            name="ck_inventory_total_nonnegative"
        ),
        CheckConstraint(
            "reserved_units >= 0",
            name="ck_inventory_reserved_nonnegative"
        ),
        CheckConstraint(
            "reserved_units <= total_units",
            name="ck_inventory_reserved_lte_total"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    room_type_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("room_types.id"),
        nullable=False
    )

    inventory_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    total_units: Mapped[int] = mapped_column(nullable=False)
    reserved_units: Mapped[int] = mapped_column(nullable=False, default=0)


class Booking(Base):
    __tablename__ = "bookings"

    __table_args__ = (
        UniqueConstraint(
            "id",
            "hotel_id",
            name="uq_booking_id_hotel"
        ),
        CheckConstraint(
            "check_in < check_out",
            name="ck_booking_valid_dates"
        ),
        CheckConstraint(
            "total_price >= 0",
            name="ck_booking_price_nonnegative"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    traveller_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("travellers.id"),
        nullable=False
    )

    hotel_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("hotels.id"),
        nullable=False
    )

    check_in: Mapped[date] = mapped_column(Date, nullable=False)
    check_out: Mapped[date] = mapped_column(Date, nullable=False)

    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="CONFIRMED"
    )

    total_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    allow_split_accommodation: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


class BookingRoom(Base):
    __tablename__ = "booking_rooms"

    __table_args__ = (
        ForeignKeyConstraint(
            ["booking_id", "hotel_id"],
            ["bookings.id", "bookings.hotel_id"],
            name="fk_booking_room_booking_hotel"
        ),
        ForeignKeyConstraint(
            ["room_type_id", "hotel_id"],
            ["room_types.id", "room_types.hotel_id"],
            name="fk_booking_room_type_hotel"
        ),
        CheckConstraint(
            "guest_count > 0",
            name="ck_booking_room_guest_count_positive"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    booking_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False
    )

    hotel_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False
    )

    room_type_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False
    )

    guest_count: Mapped[int] = mapped_column(nullable=False)

class Disruption(Base):
    __tablename__ = "disruptions"

    __table_args__ = (
        CheckConstraint(
            "disruption_type IN ('CANCELLATION', 'OVERBOOKING', "
            "'PROPERTY_UNAVAILABLE', 'BOOKING_CHANGED')",
            name="ck_disruption_type"
        ),
        CheckConstraint(
            "scope IN ('FULL_BOOKING', 'PARTIAL_BOOKING')",
            name="ck_disruption_scope"
        ),
        CheckConstraint(
            "status IN ('OPEN', 'RECOVERING', 'RESOLVED', 'FAILED')",
            name="ck_disruption_status"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    booking_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("bookings.id"),
        nullable=False
    )

    disruption_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    scope: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True
    )

    detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
    String(30),
    nullable=False,
    default="OPEN",
    server_default="OPEN"
)

class DisruptionRoom(Base):
    __tablename__ = "disruption_rooms"

    __table_args__ = (
        UniqueConstraint(
            "disruption_id",
            "booking_room_id",
            name="uq_disruption_booking_room"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    disruption_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("disruptions.id"),
        nullable=False
    )

    booking_room_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("booking_rooms.id"),
        nullable=False
    )


class RecoveryAttempt(Base):
    __tablename__ = "recovery_attempts"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )

    disruption_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("disruptions.id"), nullable=False
    )

    recovery_scope: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="PENDING",
        server_default="PENDING"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    __table_args__ = (
        CheckConstraint(
            "recovery_scope IN ('AFFECTED_ROOMS_ONLY', 'ENTIRE_BOOKING')",
            name="ck_recovery_attempt_scope"
        ),
        CheckConstraint(
            "status IN ('PENDING', 'RUNNING', 'COMPLETED', 'FAILED')",
            name="ck_recovery_attempt_status"
        ),
    )


class RecoveryTargetRoom(Base):
    __tablename__ = "recovery_target_rooms"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )

    recovery_attempt_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("recovery_attempts.id"), nullable=False
    )

    booking_room_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("booking_rooms.id"), nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "recovery_attempt_id",
            "booking_room_id",
            name="uq_recovery_attempt_booking_room"
        ),
    )


class RecoveryOption(Base):
    __tablename__ = "recovery_options"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )

    recovery_attempt_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("recovery_attempts.id"), nullable=False
    )

    total_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="PROPOSED",
        server_default="PROPOSED"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "total_price >= 0",
            name="ck_recovery_option_total_price"
        ),
        CheckConstraint(
            "status IN ('PROPOSED', 'APPROVED', 'REJECTED', 'EXPIRED')",
            name="ck_recovery_option_status"
        ),
    )


class RecoveryOptionRoom(Base):
    __tablename__ = "recovery_option_rooms"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )

    recovery_option_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("recovery_options.id"), nullable=False
    )

    room_type_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("room_types.id"), nullable=False
    )

    room_count: Mapped[int] = mapped_column(nullable=False)

    total_guest_count: Mapped[int] = mapped_column(nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "recovery_option_id",
            "room_type_id",
            name="uq_recovery_option_room_type"
        ),
        CheckConstraint(
            "room_count > 0",
            name="ck_recovery_option_room_count"
        ),
        CheckConstraint(
            "total_guest_count > 0",
            name="ck_recovery_option_guest_count"
        ),
    )
