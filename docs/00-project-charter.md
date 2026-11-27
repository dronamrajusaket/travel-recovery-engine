# Travel Recovery Engine

## What am I building?

I'm building a system that helps handle hotel booking disruptions.

Imagine someone has booked a hotel for a three-night stay, but the hotel suddenly cancels their reservation two days before arrival.

They now need somewhere else to stay. Finding another hotel is one part of the problem, but there are other things to consider:

- Is another hotel available for all three nights?
- Is it within their budget?
- Is it reasonably close to their original hotel?
- Can it accommodate everyone in their group?
- Does it meet their preferences?

The idea behind this project is to automate as much of this recovery process as possible instead of leaving the traveller to figure everything out themselves.

I'm calling it the Travel Recovery Engine.

## Why this project?

I wanted to build something that combines data science with actual software engineering.

A normal hotel recommendation system might suggest places based on price, location and ratings. I want to explore what happens when we take that a step further.

What if several bookings are disrupted at the same time? What if there are only a few suitable rooms left? What if two travellers need the same room? What happens when a booking operation fails halfway through?

These are the kinds of problems I want this project to deal with.

## What should the system do?

The initial version will cover the following:

1. Store information about hotels, rooms, bookings and travellers.
2. Detect when a booking has been disrupted.
3. Identify the traveller and understand their requirements.
4. Find alternative accommodation from the available inventory.
5. Compare alternatives based on price, distance, quality and other requirements.
6. Select suitable alternatives using an optimisation algorithm.
7. Manage the recovery process, including traveller approval.
8. Keep a record of what happened during each recovery.
9. Display the recovery process and its results through a dashboard.

## What am I building first?

I'm starting with simulated hotel and booking data rather than connecting to real hotel providers.

This lets me build and test the main functionality without depending on external APIs or real booking systems.

The first version will focus on:

- Hotel booking cancellations
- Overbooking scenarios
- Finding alternative accommodation
- Matching alternatives to traveller requirements
- Handling multiple disrupted bookings
- Avoiding conflicting room assignments
- Handling failed operations and duplicate events

Actual bookings will not be made. The system will demonstrate the workflow using simulated data.

## Technologies I'm planning to use

| Part | Technology | Why |
|---|---|---|
| Backend | Python + FastAPI | To build the application and its APIs |
| Database | PostgreSQL | To store bookings, hotels and recovery records |
| Frontend | React + TypeScript | To build the dashboard |
| Optimisation | Google OR-Tools | To find suitable alternatives while considering multiple constraints |
| Experiment tracking | MLflow | To track experiments if and when we introduce ML models |
| Containers | Docker | To run the different parts of the application |
| Testing | pytest | To check that the application behaves as expected |
| Version control | Git + GitHub | To track development and maintain the codebase |

This is the initial plan. I'll adjust the stack if implementation gives me a good reason to do so.

## What would make this project successful?

I don't just want a dashboard that displays alternative hotels.

I want to be able to demonstrate that the system can:

- Detect a disrupted booking.
- Find alternatives that actually satisfy the traveller's requirements.
- Handle situations where several travellers need alternative rooms.
- Avoid assigning the same available room to multiple bookings.
- Deal with failures without losing track of what happened.
- Show how long recovery takes and how much it costs.

## A note on the project

This is an independent portfolio project. It is inspired by real problems in the travel industry, but it does not use Booking.com's internal systems, proprietary data or infrastructure.

My goal is to build something technically meaningful that I can explain, test and demonstrate during internship and job interviews.
