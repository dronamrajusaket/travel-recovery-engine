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

