
# System Architecture

## 1. Overview

Travel Recovery Engine is a project for handling disrupted hotel bookings.

The system starts with simulated hotel, room and booking data. When a booking is disrupted, it identifies the affected travellers and searches for suitable replacement accommodation.

The goal is to handle the recovery process rather than simply recommend hotels.

## 2. Main components

### Backend API

- Built with Python and FastAPI.
- Handles bookings, disruptions and recovery requests.
- Exposes endpoints for the frontend.

### Database

- PostgreSQL will store travellers, hotels, room types, room inventory, bookings, disruptions and recovery attempts.
- SQLAlchemy will be used to interact with the database from Python.
- Database constraints and transactions will help maintain data consistency, particularly when handling room inventory.

### Frontend

- React and TypeScript.
- Will provide a dashboard to view bookings, disruptions and recovery options.

### Optimisation

- Google OR-Tools will be used to evaluate combinations of replacement rooms.
- The optimisation will consider availability, budget, location, group preferences and other constraints.

### Experiment tracking

- MLflow may be introduced if the project develops machine learning components that need experiment tracking.

## 3. Main data entities

- Traveller: Person responsible for a booking.
- Hotel: Accommodation property.
- RoomType: A type of room offered by a hotel.
- RoomInventory: Tracks the number of available rooms for each room type and date.
- Booking: Overall reservation made by a traveller.
- BookingRoom: Individual room allocation within a booking.
- Disruption: An event affecting a booking.
- DisruptionRoom: Records the original room allocations directly affected by a disruption.
- RecoveryAttempt: One attempt to recover a disrupted booking.
- RecoveryTargetRoom: Records which original room allocations the recovery attempt intends to relocate.
- RecoveryOption: A candidate replacement accommodation arrangement.
- RecoveryOptionRoom: Room allocations proposed within a recovery option.

## 4. Booking and group recovery

A booking can contain multiple room allocations.

For example, a family booking might contain four rooms for eight people. Each room is represented separately through BookingRoom, even if multiple rooms have the same room type.

A disruption can affect:
- The entire booking.
- Selected rooms within the booking.

The disruption records the rooms directly affected. The recovery process separately determines which rooms should be relocated.

This distinction is important for group bookings.

### Group recovery policy

The initial default is to keep the group together.

Each booking includes an `allow_split_accommodation` preference, which defaults to `FALSE`.

If one room becomes unavailable, the system can attempt to find replacement accommodation for the entire group rather than automatically replacing only the affected room.

The recovery process should:

1. First search for accommodation that can accommodate the entire group at one property.
2. Respect the original travel dates and other booking constraints.
3. Avoid splitting the group across properties by default.
4. Consider split accommodation only when the traveller explicitly permits it.
5. Present the proposed recovery options for approval before changing the original booking.

A recovery proposal does not automatically change or cancel unaffected original room allocations.

### Room allocation and hotel consistency

Each BookingRoom references both its booking and its hotel.

Composite foreign keys will ensure that:
- The booking belongs to the referenced hotel.
- The selected room type also belongs to that same hotel.

This prevents a room type from another hotel from being assigned to an existing booking.

## 5. Room inventory

Room availability will initially be tracked by room type and date rather than by individual physical room numbers.

Each RoomInventory record represents the inventory for one room type on one night.

Available rooms are calculated as:

`available_units = total_units - reserved_units`

Each room type can have only one inventory record per date.

### Full-stay availability

A replacement allocation must have sufficient inventory for every night of the requested stay.

The check-in date is included in the inventory calculation, while the check-out date is excluded.

For example, a stay from 20 December to 23 December requires inventory for the nights of 20, 21 and 22 December.

### Inventory updates

Inventory changes will be handled through database transactions.

The system must prevent two recovery attempts from reserving the same remaining rooms.

A recovery option is only a proposal and does not reserve inventory. Inventory is updated when an approved recovery is committed.

## 6. Recovery workflow

1. A disruption is detected or entered into the system.
2. The affected booking and room allocations are identified.
3. A recovery attempt is created.
4. The recovery target is determined using the disruption and booking preferences.
5. Candidate hotels and room combinations are evaluated against availability and other constraints.
6. Feasible options are ranked.
7. The traveller or authorised operator reviews the options.
8. Approval is obtained before a replacement is confirmed.
9. Inventory and booking changes are committed transactionally.
10. The recovery outcome is recorded.

A recovery option can contain room allocations from one or multiple hotels. Multiple hotels are considered only when the traveller permits split accommodation.

## 7. Initial technology stack

| Area | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Database access | SQLAlchemy |
| Frontend | React, TypeScript |
| Optimisation | Google OR-Tools |
| Experiment tracking | MLflow, if required |
| Containers | Docker, Docker Compose |
| Testing | pytest |
| Version control | Git, GitHub |

## 8. Development approach

The application will initially use a modular monolith rather than separate microservices.

This keeps development manageable while allowing the main areas of the application to remain separated.

The first implementation will focus on the backend, database and core recovery workflow. The frontend and optimisation logic will be added as the underlying data model becomes stable.

## 9. Current limitations

- Hotel and booking data will initially be simulated.
- No real hotel booking provider is integrated.
- Replacement options will not result in actual bookings.
- Machine learning is not required for the initial recovery workflow.
- The initial room inventory model will use room types and availability rather than individual physical room numbers.
- Guest capacity and other cross-table business rules will require application-level validation in addition to database constraints.
