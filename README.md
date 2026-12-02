# Dorm Laundry Availability Tracker

A web application concept for helping students check dormitory laundry-room availability, see estimated time remaining on active cycles, and join a machine's reservation queue.

> **Project status:** The React dashboard is connected to a FastAPI backend. Local development uses a SQLite database that is created and seeded automatically. MySQL is also supported. The dashboard currently represents one demo user (Jamie Davis); authentication is not implemented.

## Features

- View washers and dryers with their current status.
- See estimated time remaining for machines in active cycles.
- View details and cycle history for a machine.
- Start and complete cycles through the API.
- Join and leave a machine's reservation queue.
- Refresh availability every 30 seconds in the frontend. Live push updates (such as WebSockets) are not included.
- Use the interactive API documentation at `http://localhost:8000/docs`.

## Technology

- **Frontend:** React 18+, Vite
- **Backend:** FastAPI, Python 3.10+, Uvicorn
- **Database:** SQLite for local development; MySQL 8+ is also supported
- **Data access and validation:** SQLAlchemy, Pydantic, MySQL Connector/Python

## Project structure

```text
.
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── routes.py
│   │   ├── database.py
│   │   ├── demo_data.py
│   │   ├── models.py
│   │   └── schemas.py
│   ├── sql/
│   │   ├── schema.sql
│   │   └── seed.sql
│   ├── tests/
│   ├── .env.example
│   ├── requirements.txt
│   └── requirements-dev.txt
├── frontend/
│   ├── api.js
│   ├── app.jsx
│   ├── design.css
│   ├── index.html
│   ├── main.jsx
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Data model

The initial database design uses three tables:

- **`machines`** stores the laundry-room inventory and machine status.
- **`cycles`** records machine cycles, including start/end times and duration.
- **`reservations`** stores the queue of students waiting for a machine. Queue order is by `created_at`, then `id`.

For local development, the API automatically creates `backend/laundry.db` and inserts demo machines, cycles, and reservations on first start. The database file is local and ignored by Git; existing data is not reseeded or overwritten.

The optional MySQL schema and demo data are in [`backend/sql/schema.sql`](backend/sql/schema.sql) and [`backend/sql/seed.sql`](backend/sql/seed.sql). To use MySQL instead of the local SQLite database, configure `DATABASE_URL` in `backend/.env`, then run both SQL scripts in order.

Remaining time is estimated from a cycle's start time and duration. Cycle completion and machine availability are updated together in a transaction. Cycle starts and queue changes lock the machine row to prevent conflicting concurrent actions.

## API

The FastAPI service provides interactive API documentation at `http://localhost:8000/docs`.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/machines` | List machines, status, and estimated remaining cycle time |
| `GET` | `/api/machines/{id}` | Get machine details, cycle history, and queue |
| `POST` | `/api/cycles/start` | Start a cycle on an available machine |
| `PUT` | `/api/cycles/complete/{id}` | Complete an active cycle and update machine status |
| `POST` | `/api/reservations` | Add a student to a machine's queue |
| `DELETE` | `/api/reservations/{id}` | Remove a reservation |

## Development setup

### Prerequisites

- Python 3.13 (stable release)
- Node.js 18 or later (npm is included with Node.js)

MySQL is optional for local development.

### One-time setup

From the project folder in PowerShell, install backend and frontend dependencies:

```powershell
cd backend
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cd ..
cd frontend
npm install
cd ..
```

### Start the app

From the project folder, run `devup` in Command Prompt or PowerShell. You can also run it while in the `backend` folder. The servers run in the same terminal, and Vite opens the app in your browser. Press **Ctrl+C** in that terminal to stop both. The API docs are at `http://localhost:8000/docs`.

The `devup.cmd` wrappers work in Command Prompt; `devup.ps1` is the project launcher. The local PowerShell profile function is specific to this computer and is optional.

### Optional MySQL configuration

Install and start MySQL 8, then run `backend/sql/schema.sql` and `backend/sql/seed.sql` in that order. Copy `backend/.env.example` to `backend/.env`, uncomment and set `DATABASE_URL` to your MySQL connection string. Keep `.env` local; it is ignored by Git. After configuration, `devup` starts the API and frontend against MySQL.

### Run the tests

The API tests use an in-memory SQLite database, so they do not require a MySQL server:

```powershell
cd backend
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Contributing

Contributions are welcome. Please open an issue to discuss significant changes before submitting a pull request.
