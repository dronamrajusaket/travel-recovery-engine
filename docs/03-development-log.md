# Development Log

This file tracks what I build, the decisions I make and the problems I encounter during development.

The aim is to keep a useful record of the project's progress and understand why certain technical choices were made.

---

## 15 November 2026 — Development Environment Setup

### What I did

Prepared the development environment before starting the application.

The machine runs Windows, so I installed WSL 2 with Ubuntu and configured Docker Desktop to use the WSL 2 backend.

### Tools and versions

- Operating system: Windows 11
- WSL: 3.0.5.0
- WSL kernel: 6.18.58.1-microsoft-standard-WSL2
- Linux distribution: Ubuntu
- Python: 3.13.14
- Git: 2.47.1
- Docker: 29.7.2
- Docker Compose: v5.4.0
- Docker Desktop: 4.88.1

### Problems I ran into

Docker Desktop initially failed to start its Linux engine.

I checked whether WSL was working independently and confirmed that Ubuntu could run correctly.

After troubleshooting, I completely closed Docker Desktop, ran:

`wsl --shutdown`

Then I started Docker Desktop again.

This resolved the startup issue.

### How I checked that it worked

First, I ran:

`docker info`

This returned information about the Docker server, including its Linux kernel, storage driver and available resources.

Then I ran:

`docker run --rm hello-world`

Docker downloaded the image, created a container, executed it and displayed the message "Hello from Docker!".

This confirmed that Docker could actually run containers.

### Things I learned

- WSL 2 provides a Linux environment on Windows.
- Docker Desktop uses its Linux backend to run Linux containers.
- The Docker CLI communicates with the Docker Engine.
- Images are templates used to create containers.
- A successful Docker CLI installation does not automatically mean the Engine is running.

---

## 16 November 2026 — Repository Initialisation

### What I did

Created an empty project directory and initialised a local Git repository using:

`git init`

Changed the default branch to:

`git branch -M main`

Created the initial project directories:

- `backend/`
- `frontend/`
- `docs/`
- `tests/`

Also created a root `.gitignore` file.

### Why I started with Git

I want to track changes from the beginning rather than upload the entire project only after it is finished.

Git will make it easier to review changes, recover earlier versions and understand how the application developed.

### Why I created a .gitignore

The file prevents unnecessary or sensitive files from being tracked, including:

- Python virtual environments
- Cache files
- Local environment variables
- Generated build files

### Current status

- [x] Local Git repository created
- [x] Main branch configured
- [x] Git author configuration completed locally
- [x] Initial folder structure created
- [x] .gitignore created
- [ ] GitHub remote configured
- [ ] Python virtual environment created
- [ ] Backend setup started
- [ ] Database setup started

## 16 November 2026 – First FastAPI application and tests

I created the first version of the FastAPI backend.

The application currently has two GET endpoints:
- `/` returns a message confirming that the API is running.
- `/health` returns the current health status.

I used Uvicorn to run the application locally. On this Windows setup, I configured Uvicorn to use the h11 HTTP implementation because Windows Code Integrity blocked the optional httptools extension.

I also created the first automated tests using pytest and FastAPI's TestClient.

Both tests passed:
- Root endpoint: passed
- Health endpoint: passed

The tests check the HTTP status code and the JSON response. They run directly against the FastAPI application without needing a separate Uvicorn server.

One deprecation warning appeared regarding the HTTPX testing dependency. The tests still passed, and this will be reviewed during dependency maintenance.

### What I learned

- How FastAPI registers endpoints using decorators.
- How Uvicorn runs an ASGI application.
- How HTTP GET requests work.
- How TestClient sends requests directly to a FastAPI application.
- How pytest discovers and executes test functions.
- How assertions verify expected API behaviour.

## 26 November 2026 — Database models and first data API endpoint

Created the first SQLAlchemy models for travellers, hotels and room types. These models were used to create the corresponding tables in PostgreSQL.

Added sample data for one traveller, one hotel and two room types. Wrote a small query script to retrieve room types belonging to a hotel and order them by price.

Added a new API endpoint:

`GET /hotels/{hotel_id}/room-types`

The endpoint accepts a hotel UUID, checks whether the hotel exists, and retrieves its associated room types. If the hotel does not exist, it returns HTTP 404.

Added automated tests for successful retrieval and missing hotels. All six tests currently pass.

### What I learned

- Defining SQLAlchemy models and mapping them to PostgreSQL tables.
- Creating tables using SQLAlchemy metadata.
- Inserting and retrieving records using database sessions.
- Filtering records using foreign keys.
- Connecting database queries to FastAPI endpoints.
- Testing successful API responses and error handling.

## 26 November 2026 — Room inventory and availability checks

Added the RoomInventory model and created its PostgreSQL table. Inventory is tracked separately for each room type and date.

Added database constraints to prevent negative inventory, over-reservation and duplicate records for the same room type and date.

Created sample inventory for Standard Double and Family Room across three nights. Wrote a query to retrieve inventory alongside room type information and calculate available rooms.

Implemented a full-stay availability check. The function checks every night between check-in and checkout, excluding the checkout date. A room type is considered unavailable if even one night has insufficient inventory or a missing inventory record.

Added automated tests covering available stays, unavailable stays, multiple room requirements, missing room types and invalid dates.

All 11 tests currently pass.

### What I learned

- SQLAlchemy joins between related tables.
- How to model inventory by date.
- How database constraints protect inventory consistency.
- How to check availability across an entire stay.
- How to return reusable results from application functions.
- How to test business rules with pytest.

## 27 November 2026 — Database foundation and Git setup

### Database models completed

Completed the planned set of 12 database models:

- Traveller
- Hotel
- RoomType
- RoomInventory
- Booking
- BookingRoom
- Disruption
- DisruptionRoom
- RecoveryAttempt
- RecoveryTargetRoom
- RecoveryOption
- RecoveryOptionRoom

The corresponding PostgreSQL tables were created and inspected.

Database constraints were manually verified, including foreign keys, composite foreign keys, unique constraints and check constraints.

Particular attention was given to maintaining consistency between bookings, hotels and room allocations, preventing invalid inventory values, and avoiding duplicate recovery targets and allocations.

### Recovery data structure

The database now supports the initial structure needed for disruption recovery.

A disruption can be associated with affected rooms, followed by one or more recovery attempts. Each attempt can identify the rooms it intends to replace and store proposed recovery options with their room allocations.

Recovery options remain proposals until approved. The database structure also supports keeping groups together by default while allowing split accommodation when explicitly permitted.

### Testing

Ran the full existing pytest suite.

- 11 tests passed.
- One non-fatal Starlette deprecation warning was reported.
- The newer recovery models and their database constraints were manually checked using SQL.

Automated tests specifically covering the newer recovery models still need to be added.

### Git and GitHub setup

Initialised Git version control and configured `.gitignore` to exclude environment files, virtual environments, caches and other unnecessary files.

Created the first commit:

`9e5adb5 — Initial project setup and database foundation`

Connected the local repository to GitHub and successfully pushed the `main` branch.

The initial commit contains 22 files covering the backend, database setup, tests, documentation and Docker configuration.

### Current status

The initial backend and database foundation is in place. The project is now version-controlled and backed up on GitHub.

The next development phase will focus on implementing the recovery workflow, including disruption processing, candidate discovery and recovery option generation.


## 30 November 2026 — Recovery service and API implementation

### Recovery service

Implemented the first version of the recovery orchestration service in:

`backend/services/recovery_service.py`

The `start_recovery()` function handles the initial recovery workflow.

It retrieves and locks the disruption record, validates its status and checks whether another active recovery attempt already exists.

The service then determines which booking rooms need recovery.

The recovery scope follows these rules:

- A full-booking disruption targets every room.
- A partial disruption targets only affected rooms when splitting accommodation is allowed.
- If splitting is not allowed, all rooms in the booking are targeted, even when only some rooms are affected.
- A partial disruption with no recorded affected rooms is rejected.

Once validation succeeds, the service creates a recovery attempt, records its target rooms and changes the disruption status to `RECOVERING`.

These changes are committed together in a database transaction. If an error occurs, the transaction is rolled back.

The disruption record is retrieved using a row-level lock to help prevent concurrent requests from starting multiple recovery attempts.

### Isolated test database

Created a separate PostgreSQL database:

`travel_recovery_test`

Added reusable pytest fixtures in `tests/conftest.py`.

The test setup creates a clean database schema for each test and provides reusable traveller, hotel, room type, booking, room allocation and disruption data.

This keeps recovery service tests isolated from the development database.

### Recovery service tests

Created `tests/test_recovery_service.py` with seven automated tests covering:

- Full-booking recovery.
- Partial recovery when splitting is allowed.
- Group preservation when splitting is not allowed.
- Rejection of disruptions that are not OPEN.
- Rejection of duplicate active recovery attempts.
- Rejection of nonexistent disruptions.
- Rejection of partial disruptions without affected-room records.

During testing, I encountered a transaction rollback issue. An existing recovery attempt had only been flushed, not committed, before the service was called. The service correctly rolled back the uncommitted transaction. I changed the test setup to commit the existing attempt first.

All seven recovery service tests now pass.

### Recovery API endpoint

Added a new endpoint to `backend/main.py`:

`POST /disruptions/{disruption_id}/recovery-attempts`

The endpoint calls the recovery service and returns:

- Recovery attempt ID.
- Disruption ID.
- Recovery scope.
- Attempt status.
- Target room IDs.

It also translates service errors into HTTP responses:

- `404` when the disruption does not exist.
- `409` when recovery cannot start because of a state or business-rule conflict.

### API integration tests

Extended `tests/test_api.py` with three recovery API tests:

- Successful recovery attempt creation.
- Request for a nonexistent disruption.
- Request when an active recovery attempt already exists.

These tests use a dependency override to connect the API to the isolated test database.

All seven API tests pass, including the four existing API tests.

### Full test results

Ran the complete pytest suite:

`python -m pytest -v`

Result:

- 21 tests passed.
- No test failures.
- One non-fatal Starlette deprecation warning related to HTTPX and TestClient.

### What I learned

- How to structure business logic separately from API routes.
- How SQLAlchemy transactions, commits, flushes and rollbacks work.
- How PostgreSQL row-level locking helps protect against concurrent operations.
- How to create isolated database fixtures for automated tests.
- How to use FastAPI dependency overrides during integration testing.
- How to translate application-level errors into appropriate HTTP status codes.
- How to test business rules and API behaviour independently.

### Current status

The initial recovery orchestration workflow is implemented and accessible through the API.

The next phase will focus on recovery option generation: discovering alternative accommodation, checking inventory, validating room capacity and eventually ranking feasible recovery options.

The recovery workflow currently creates recovery attempts and target-room records. It does not yet generate or book alternative accommodation.


## 5 December 2026 — Availability Refactoring and Candidate Discovery

### Availability checker refactoring

Refactored the availability checker in `backend/check_availability.py` to support reuse by other backend services.

Added `check_room_type_availability()`, which accepts an existing SQLAlchemy database session and a room type ID.

The function validates:

- Check-in and check-out dates.
- Requested room quantity.
- Availability for every night of the stay.
- Sufficient inventory on each night.
- Missing inventory records.

Retained the existing name-based `check_availability()` function as a convenience wrapper.

### Candidate discovery service

Implemented `backend/services/candidate_service.py` with the `find_recovery_candidates()` function.

The service:

1. Loads a recovery attempt and its associated disruption and booking.
2. Retrieves the rooms targeted for recovery.
3. Finds room types at alternative hotels, excluding the original hotel.
4. Checks that each room type can accommodate the largest target-room guest count.
5. Checks that enough rooms are available for the entire stay.
6. Returns feasible candidates without creating recovery options or reserving inventory.

The initial implementation uses one room type at one alternative hotel per candidate. More complex combinations involving multiple room types or hotels can be introduced later.

### Testing

Added `tests/test_availability_service.py` to test the reusable availability function.

Added `tests/test_candidate_service.py` with five tests covering:

- Successful discovery of an available alternative hotel.
- Insufficient inventory on one night.
- Insufficient room capacity.
- Missing inventory records.
- Nonexistent recovery attempts.

Ran the complete test suite:

`python -m pytest -v`

Result:

- 31 tests passed.
- No test failures.
- One non-fatal Starlette deprecation warning related to HTTPX and TestClient.

### What I learned

- How to design reusable service functions around existing SQLAlchemy sessions.
- How to query related database records using SQLAlchemy joins.
- How to separate candidate discovery from recovery-option persistence.
- Why inventory must be validated across every night of a stay.
- Why missing inventory data must not be treated as available inventory.
- How to test business rules using isolated database fixtures.

### Current status

The backend can now create recovery attempts and discover feasible alternative accommodation candidates.

Candidate discovery is currently read-only. It does not yet persist recovery options, rank candidates, reserve inventory or complete replacement bookings.

The next phase will focus on turning feasible candidates into recovery options and developing a ranking strategy.