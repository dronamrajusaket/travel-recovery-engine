# Technical Decisions

This document records the main technical decisions made during development and why they were chosen.

## 1. Modular monolith instead of microservices

**Decision:** Start with a modular monolith.

**Reasoning:**

The project has several connected areas, including bookings, disruptions, recovery and optimisation. They need to work together closely.

Starting with microservices would introduce additional deployment, communication and debugging complexity before there is a clear need for it.

A modular monolith keeps the application simpler while allowing each area to have its own responsibilities.

**Reconsider later if:** Individual components need independent deployment or scaling.

## 2. Separate bookings from room allocations

**Decision:** Use separate Booking and BookingRoom entities.

**Reasoning:**

One booking can contain multiple rooms. Treating the entire booking as one room allocation would make group bookings and partial disruptions difficult to handle.

For example, a family might book four rooms under one reservation. Each room needs to be tracked independently, even though they belong to the same booking.

This also allows the system to preserve unaffected rooms when only part of a booking is disrupted.

## 3. Separate disruptions from recovery attempts

**Decision:** A disruption and a recovery attempt will be separate entities.

**Reasoning:**

A disruption describes what went wrong. A recovery attempt describes what the system did in response.

One disruption may require multiple recovery attempts. For example, the first attempt might fail because there are no suitable alternatives, while a later attempt may find available accommodation.

Keeping them separate allows us to track retries and their outcomes without overwriting the original disruption.

## 4. Separate affected rooms from recovery target rooms

**Decision:** Use DisruptionRoom and RecoveryTargetRoom separately.

**Reasoning:**

The rooms directly affected by a disruption are not necessarily the only rooms we want to relocate.

For example, if one room in a family booking becomes unavailable, the system may attempt to relocate the entire group to keep everyone together.

DisruptionRoom records which original rooms were affected.

RecoveryTargetRoom records which original room allocations the recovery process intends to replace.

This distinction keeps the disruption record accurate while allowing the recovery process to consider the wider needs of the group.

## 5. Keep groups together by default

**Decision:** Do not split a group across multiple hotels unless the traveller explicitly permits it.

**Reasoning:**

Replacing rooms independently could leave a family or group spread across different properties.

The recovery process should first search for accommodation that can fit the entire group at one property.

If that is not possible, split accommodation can be considered only when the traveller has allowed it.

This preference will be stored in the Booking table using `allow_split_accommodation`, which defaults to `FALSE`.

The system should present options for approval before making changes to the original booking.

## 6. Use room types instead of physical room numbers initially

**Decision:** Model room categories rather than individual physical hotel rooms in the first version.

**Reasoning:**

The initial goal is to evaluate whether a hotel can accommodate a booking, not to reproduce the internal room-management system of a hotel.

Room types and available quantities are enough to begin testing the recovery logic.

Individual room numbers could be introduced later if the inventory model requires them.

## 7. Use PostgreSQL for persistent storage

**Decision:** Use PostgreSQL as the main database.

**Reasoning:**

The project contains connected entities such as bookings, room allocations, disruptions and recovery attempts.

A relational database provides foreign keys, transactions and constraints that help maintain consistency.

These are particularly important when multiple recovery operations compete for limited room inventory.

## 8. Use simulated data initially

**Decision:** Start with simulated hotel, room and booking data.

**Reasoning:**

There is no dependency on a real hotel provider during the initial development stage.

Simulated data allows the recovery workflow and optimisation logic to be developed and tested under controlled conditions.

A real provider integration can be considered later if the project scope allows it.

## 9. Keep machine learning optional

**Decision:** Do not force machine learning into the initial recovery workflow.

**Reasoning:**

Finding feasible room combinations and checking booking constraints are primarily optimisation and software engineering problems.

OR-Tools is a better initial fit for those tasks.

Machine learning can be considered later for a justified problem, such as predicting disruption likelihood or estimating recovery demand.

## 10. Track room inventory by room type and date

**Decision:** Use a RoomInventory table to track the number of rooms available for each room type on each night.

**Reasoning:**

Tracking individual physical room numbers would add unnecessary complexity to the initial version.

Instead, each inventory record stores the total number of rooms and the number currently reserved for a particular room type and date.

Available inventory is calculated as:

`available_units = total_units - reserved_units`

A unique constraint on `(room_type_id, inventory_date)` prevents duplicate inventory records for the same room type and night.

This approach also allows the total inventory to vary between dates.

## 11. Require availability for the entire stay

**Decision:** A replacement room allocation must have sufficient inventory for every night of the requested stay.

**Reasoning:**

Finding a room for only part of the requested stay does not solve the original accommodation problem.

For example, a booking from 20 December to 23 December requires availability for the nights of 20, 21 and 22 December.

The check-in date is included, while the check-out date is excluded.

If sufficient inventory is missing for even one night, that proposed allocation is considered infeasible.

## 12. Use composite foreign keys for booking and room consistency

**Decision:** Use composite foreign keys to ensure that a BookingRoom references a room type belonging to the same hotel as its booking.

**Reasoning:**

Booking and RoomType each have a hotel reference.

Without an additional constraint, it would be possible to assign a room type from a different hotel to an existing booking.

To prevent this, BookingRoom will also store `hotel_id`.

The database will enforce the following relationships:

- `(booking_id, hotel_id)` references `(id, hotel_id)` in Booking.
- `(room_type_id, hotel_id)` references `(id, hotel_id)` in RoomType.

Both referenced column pairs will have unique constraints.

This adds some duplicated information but allows PostgreSQL to enforce the relationship directly.

## 13. Allow recovery options to contain multiple hotel allocations

**Decision:** A RecoveryOption can contain room allocations from one or multiple hotels.

**Reasoning:**

The default recovery policy is to keep groups together.

However, if the traveller explicitly permits split accommodation, the system should be able to represent an option involving multiple properties.

Rather than storing one `hotel_id` in RecoveryOption, each RecoveryOptionRoom references a RoomType.

The hotel for each proposed allocation can then be identified through its RoomType.

This avoids restricting every recovery option to a single hotel.

## 14. Use transactions for inventory updates

**Decision:** Handle inventory changes inside database transactions.

**Reasoning:**

Multiple recovery attempts could