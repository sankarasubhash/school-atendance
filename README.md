# SmartAttend – Student Attendance API

SmartAttend is a modular FastAPI and PostgreSQL service for managing students, teachers, class sections, daily attendance, and attendance analytics. It addresses the duplicate-prone registers and spreadsheets common in schools by enforcing a single attendance entry per student per day and producing consistent reports.

## Features

- Student and teacher CRUD with soft deletion.
- Academic year, class, and section management with teacher assignment.
- Batch attendance recording with all-or-nothing validation and database uniqueness protection.
- PRESENT, ABSENT, LATE, and HALF_DAY statuses.
- Student, class, daily, and configurable low-attendance reports, including optional date windows.
- Deterministic, rerunnable fictional demo data.
- Alembic schema migrations and pytest API coverage.

## Stack and architecture

Python 3.11+, FastAPI, SQLAlchemy 2, Pydantic 2, PostgreSQL via Psycopg 3, Alembic, pytest, and HTTPX. Routers handle HTTP concerns, schemas validate input and output, models define persistence, and services hold attendance/report calculations. PostgreSQL is the development/production target. Tests use an isolated in-memory SQLite database and never use the configured development database.

## Layout

```text
app/                 API, settings, models, schemas, database
app/routers/         students, teachers, classes, attendance, reports
app/services/        attendance transaction and report calculations
alembic/             migration environment and initial revision
scripts/seed_data.py idempotent fictional data generator
tests/               isolated API tests
```

## Schema relationships

- A class section belongs to an academic year and has one assigned teacher. Its `(class_name, section, academic_year)` tuple is unique.
- Students belong to a class and repeat its section for straightforward filtering.
- Attendance references a student, class, and marking teacher. `(student_id, attendance_date)` is unique; attendance is retained for audit when a DELETE API call is made only if the record has no references, otherwise deletion is rejected. Student and teacher deletes are soft deletes.
- Timestamps use timezone-aware SQLAlchemy columns.

## Windows 10/11 setup

1. Install Python 3.11+ and PostgreSQL 15+; ensure PostgreSQL's `bin` directory is on PATH if you want to use `psql`.
2. Create a PostgreSQL role and database using your own credentials. Example in `psql` as a database administrator:

   ```sql
   CREATE ROLE attendance_user LOGIN PASSWORD 'choose-a-local-password';
   CREATE DATABASE smart_attendance OWNER attendance_user;
   ```

3. From this directory, create and activate a virtual environment, install dependencies, and create your private `.env`:

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   Copy-Item .env.example .env
   notepad .env
   ```

4. Set `DATABASE_URL` in `.env` to `postgresql+psycopg://ROLE:PASSWORD@localhost:5432/smart_attendance`, URL-encoding special characters in the password. Never commit `.env`.
5. Apply schema and seed data:

   ```powershell
   alembic upgrade head
   python -m scripts.seed_data
   ```

6. Start the service:

   ```powershell
   uvicorn app.main:app --reload
   ```

Swagger UI is at <http://127.0.0.1:8000/docs>; health is `/health`.

## Migration commands

```powershell
alembic upgrade head
alembic revision --autogenerate -m "describe schema change"
alembic downgrade -1
```

Review generated migrations before applying them. The initial migration creates the SQLAlchemy metadata schema.

## API reference

All business endpoints use `/api/v1` and JSON. Errors use standard FastAPI status codes; uniqueness conflicts return 409, invalid business input 422, and missing resources 404. List endpoints support pagination where applicable.

| Method | Path | Purpose |
|---|---|---|
| POST, GET | `/students` | Create and filter/list students (`class_id`, `section`, `is_active`) |
| GET, PUT, DELETE | `/students/{student_id}` | Retrieve, update, or soft-delete student |
| POST, GET | `/teachers` | Create and list teachers |
| GET, PUT, DELETE | `/teachers/{teacher_id}` | Retrieve, update, or soft-delete teacher |
| POST, GET | `/classes` | Create and list classes (optional `academic_year`) |
| GET, PUT | `/classes/{class_id}` | Retrieve class with students or update it |
| POST | `/attendance/mark` | Atomically record attendance batch |
| GET | `/attendance` | Filter by `attendance_date`, `start_date`, `end_date`, `student_id`, `class_id`, `status` |
| GET | `/attendance/{attendance_id}` | Retrieve record |
| GET | `/attendance/student/{student_id}` | Student attendance history |
| GET | `/attendance/class/{class_id}` | Class attendance history |
| PUT, DELETE | `/attendance/{attendance_id}` | Update or delete one record (delete constrained by FK audit references) |
| GET | `/reports/student/{student_id}` | Student totals and percentage; optional date window |
| GET | `/reports/class/{class_id}` | Class summary; optional date window |
| GET | `/reports/daily?attendance_date=YYYY-MM-DD` | Daily summary |
| GET | `/reports/low-attendance?threshold=75` | Students below threshold; optional `start_date` and `end_date` |

Batch example:

```json
{
  "class_id": 1,
  "attendance_date": "2026-12-15",
  "marked_by": 1,
  "records": [
    {"student_id": 1, "status": "PRESENT", "remarks": ""},
    {"student_id": 2, "status": "ABSENT", "remarks": "Not present"},
    {"student_id": 3, "status": "LATE", "remarks": "Arrived late"}
  ]
}
```

Dates in the future, inactive teachers/students, students outside the selected class, and duplicate student IDs are rejected. A batch either commits fully or leaves no attendance rows.

## Attendance calculation

`(PRESENT + LATE + 0.5 × HALF_DAY) / total marked days × 100`; ABSENT contributes zero. For 18 PRESENT, 2 LATE, 2 HALF_DAY, and 3 ABSENT days: `(18 + 2 + 1) / 25 × 100 = 84%`. No marked days yields 0% and a `NO RECORDS` status.

## Tests

```powershell
pytest -q
```

The test fixture creates an isolated in-memory database and replaces the application session dependency. It does not connect to PostgreSQL.

## Demo dataset

`python -m scripts.seed_data` inserts 4 fictional Indian teachers, 4 sections, 40 fictional students, and up to 30 past attendance days per student. It preserves existing rows and can be rerun. Email addresses use the reserved `.example` domain.

## Future improvements

Authentication and role-based authorization, class timetable/session tracking, pagination on all history routes, richer exports, and database-backed audit events.
