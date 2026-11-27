
# Database Design

## 1. Overview

The database will store travellers, hotels, bookings, room availability, disruptions and recovery attempts.

PostgreSQL will be used because the system relies on relationships between these entities and needs reliable transactions when handling room inventory.

The initial database design uses a relational model. The system will start with simulated hotel and booking data rather than live booking-provider integrations.

## 2. Main entities

The database will initially contain the following tables:

1. Traveller
2. Hotel
3. RoomType
4. RoomInventory
5. Booking
6. BookingRoom
7. Disruption
8. DisruptionRoom
9. RecoveryAttempt
10. RecoveryTargetRoom
11. RecoveryOption
12. RecoveryOptionRoom

## 3. Traveller and hotel information

### Traveller

Stores basic information about the person who made a booking.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| name | VARCHAR | Traveller's name |
| email | VARCHAR | Contact email |
| created_at | TIMESTAMP | Record creation time |

### Hotel

Stores information about accommodation properties.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| name | VARCHAR | Hotel name |
| address | TEXT | Hotel address |
| city | VARCHAR | City |
| country | VARCHAR | Country |
| latitude | DECIMAL | Geographic latitude |
| longitude | DECIMAL | Geographic longitude |
| star_rating | DECIMAL | Hotel rating |
| created_at | TIMESTAMP | Record creation time |

### RoomType

Stores the different room categories offered by a hotel.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| hotel_id | UUID | Foreign key referencing Hotel |
| name | VARCHAR | Room category |
| max_guests | INTEGER | Maximum guest capacity per room |
| base_price | DECIMAL | Indicative nightly price |

A hotel can have multiple room types.

The following unique constraint will also apply:

- `UNIQUE (id, hotel_id)`

This allows other tables to reference a room type together with its hotel.

## 4. Room inventory

### RoomInventory

Tracks the number of rooms available for each room type on each night.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| room_type_id | UUID | Foreign key referencing RoomType |
| inventory_date | DATE | Date on which the room night begins |
| total_units | INTEGER | Total rooms available |
| reserved_units | INTEGER | Rooms currently reserved |

The following constraints will apply:

- `total_units` must be zero or greater.
- `reserved_units` must be zero or greater.
- `reserved_units` cannot exceed `total_units`.
- Each room type can have only one inventory record per date.

Available rooms will be calculated rather than stored:

`available_units = total_units - reserved_units`

### Full-stay availability

A hotel is considered feasible only if sufficient inventory exists for every night of the requested stay.

For example:

- Check-in: 20 December
- Check-out: 23 December
- Required nights: 20, 21 and 22 December

If the required room type is unavailable on even one of these nights, the proposed allocation is not feasible.

The check-out date is excluded from the inventory calculation.

## 5. Booking information

### Booking

Represents a traveller's hotel reservation.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| traveller_id | UUID | Foreign key referencing Traveller |
| hotel_id | UUID | Foreign key referencing Hotel |
| check_in | DATE | Arrival date |
| check_out | DATE | Departure date |
| status | VARCHAR | Booking status |
| total_price | DECIMAL | Total booking price |
| allow_split_accommodation | BOOLEAN | Whether the traveller explicitly permits accommodation across multiple hotels |
| created_at | TIMESTAMP | Record creation time |

The following constraints will apply:

- `allow_split_accommodation` defaults to `FALSE`.
- `check_in` must be earlier than `check_out`.
- `UNIQUE (id, hotel_id)`.

The composite unique constraint allows BookingRoom to reference the booking and its hotel together.

### BookingRoom

Represents an individual room allocation within a booking.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| booking_id | UUID | Part of a composite foreign key referencing Booking |
| hotel_id | UUID | Part of two composite foreign keys referencing Booking and RoomType |
| room_type_id | UUID | Part of a composite foreign key referencing RoomType |
| guest_count | INTEGER | Number of guests in this room allocation |

Each row represents one allocated room. A booking containing four rooms will therefore have four BookingRoom records.

This allows the system to identify and recover individual rooms when only part of a booking is disrupted.

The following composite foreign keys will apply:

```sql
FOREIGN KEY (booking_id, hotel_id)
    REFERENCES Booking(id, hotel_id);

FOREIGN KEY (room_type_id, hotel_id)
    REFERENCES RoomType(id, hotel_id);
```

These constraints ensure that the room type assigned to a BookingRoom belongs to the same hotel as its booking.

Guest count must be positive and cannot exceed the maximum capacity of the selected room type.

## 6. Disruption information

### Disruption

Represents an event that affects an existing booking.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| booking_id | UUID | Foreign key referencing Booking |
| disruption_type | VARCHAR | Type of disruption |
| scope | VARCHAR | FULL_BOOKING or PARTIAL_BOOKING |
| description | TEXT | Details of the disruption |
| detected_at | TIMESTAMP | When the disruption was detected |
| status | VARCHAR | Current disruption status |

### DisruptionRoom

Identifies the original room allocations directly affected by a disruption.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| disruption_id | UUID | Foreign key referencing Disruption |
| booking_room_id | UUID | Foreign key referencing BookingRoom |

This separation allows a disruption to affect selected rooms without automatically treating the entire booking as cancelled.

## 7. Recovery workflow

### RecoveryAttempt

Represents one attempt to find replacement accommodation for a disruption.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| disruption_id | UUID | Foreign key referencing Disruption |
| recovery_scope | VARCHAR | AFFECTED_ROOMS_ONLY or ENTIRE_BOOKING |
| status | VARCHAR | Current recovery status |
| started_at | TIMESTAMP | Start time |
| completed_at | TIMESTAMP | Completion time |

### RecoveryTargetRoom

Identifies the original room allocations included in a recovery attempt.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| recovery_attempt_id | UUID | Foreign key referencing RecoveryAttempt |
| booking_room_id | UUID | Foreign key referencing BookingRoom |

The recovery targets may include unaffected rooms if the system needs to relocate the entire group together.

### RecoveryOption

Represents one possible replacement accommodation arrangement for a recovery attempt.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| recovery_attempt_id | UUID | Foreign key referencing RecoveryAttempt |
| total_price | DECIMAL | Total proposed price |
| status | VARCHAR | Proposed, approved or rejected |
| created_at | TIMESTAMP | When the option was created |

A recovery option can contain room allocations from one or multiple hotels. The destination hotel for each allocation can be identified through its RoomType.

### RecoveryOptionRoom

Stores the room allocations proposed by a recovery option.

| Column | Type | Description |
|---|---|---|
| id | UUID | Primary key |
| recovery_option_id | UUID | Foreign key referencing RecoveryOption |
| room_type_id | UUID | Foreign key referencing RoomType |
| room_count | INTEGER | Number of rooms proposed |
| total_guest_count | INTEGER | Total number of guests accommodated by this allocation |

An option must provide sufficient accommodation for the full requested stay.

If group splitting is not explicitly allowed, all proposed rooms must belong to the same hotel.

The total guest capacity of an allocation must not exceed the combined capacity of its proposed rooms.

## 8. Important database rules

1. A booking can contain multiple room allocations.
2. A disruption can affect either an entire booking or selected room allocations.
3. Recovery targets are stored separately from directly affected rooms.
4. Groups should stay together by default.
5. Splitting a group across hotels requires explicit permission.
6. A recovery option must have sufficient inventory for every night.
7. A replacement option must be approved before any booking changes are made.
8. Inventory updates must be transactional to prevent two recovery attempts from reserving the same remaining rooms.
9. The system must maintain a record of recovery attempts and their outcomes.

## 9. Additional constraints and consistency rules

### Booking consistency

- Check-in must be earlier than check-out.
- Every BookingRoom must reference a room type belonging to the hotel's booking.
- Guest count must be positive and cannot exceed the room type's maximum capacity.
- `allow_split_accommodation` defaults to `FALSE`.

### Duplicate prevention

- A disruption must not contain the same BookingRoom more than once.
- A RecoveryTargetRoom must not contain the same BookingRoom more than once within the same recovery attempt.
- Inventory must have a unique record for each room type and inventory date.

### Recovery option consistency

- A RecoveryOption can contain multiple proposed room allocations.
- Each proposed allocation references a room type, from which its hotel can be identified.
- All proposed rooms must belong to one hotel unless the traveller explicitly permits splitting.
- Each proposed room allocation must satisfy guest capacity and full-stay availability.
- Recovery options remain proposals until approved.

### Inventory concurrency

Inventory updates must be handled inside database transactions.

When multiple recovery attempts compete for the same remaining inventory, the database must prevent the available room count from becoming negative or exceeding total inventory.

A proposed recovery option does not reserve inventory. Inventory is updated only when an approved recovery is committed.

### Data integrity

Primary keys, foreign keys, unique constraints and check constraints will be used wherever appropriate.

Application-level validation will complement database constraints, but critical inventory and relationship rules must also be protected at the database level.

## 10. Implementation status

This document describes the planned database structure. The tables, relationships and constraints have not yet been implemented.
