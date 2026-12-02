# Dorm Laundry Availability Tracker

A web application concept for helping students check dormitory laundry-room availability, see estimated time remaining on active cycles, and join a machine's reservation queue.

> **Project status:** The React dashboard is connected to a FastAPI backend and MySQL database. The sample SQL scripts populate a demo laundry room. The dashboard currently represents one demo user (Jamie Davis); authentication is not implemented.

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
- **Database:** MySQL 8+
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

The schema and demo data are in [`backend/sql/schema.sql`](backend/sql/schema.sql) and [`backend/sql/seed.sql`](backend/sql/seed.sql). Run the schema first, then the seed script, from MySQL Workbench or the MySQL command line. The scripts can be run again without duplicating the demo inventory, cycles, or reservations.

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

- Python 3.10 or later
- MySQL 8 or later
- Node.js 18 or later (npm is included with Node.js)

### Set up the database

Run `backend/sql/schema.sql` and then `backend/sql/seed.sql` using MySQL Workbench, or run these commands from the repository root in Command Prompt:

```sh
mysql -u root -p < backend\sql\schema.sql
mysql -u root -p < backend\sql\seed.sql
```

### Configure and start the backend

In PowerShell, from the repository root:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env` and replace `change_me` in `DATABASE_URL` with your MySQL password. Keep this file local; it is ignored by Git. Then start the API from the `backend` directory:

```powershell
uvicorn app.main:app --reload
```

### Start the frontend

In a second terminal, from the repository root:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite (normally `http://localhost:5173/`). Vite proxies `/api` requests to `http://localhost:8000`. Keep both servers running while using the site.

### Run the tests

The API tests use an in-memory SQLite database, so they do not require a MySQL server:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Contributing

Contributions are welcome. Please open an issue to discuss significant changes before submitting a pull request.
