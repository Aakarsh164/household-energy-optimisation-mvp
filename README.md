# Household Energy Optimisation MVP

A local MVP for recording household appliance usage, estimating electricity consumption, and persisting tariff-shift analyses.

## Run

Terminal 1:

```powershell
cd backend
& "..\.venv\Scripts\python.exe" -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Terminal 2:

```powershell
cd frontend
$env:PATH='C:\Program Files\nodejs;' + $env:PATH
npm run dev
```

Open http://127.0.0.1:5173. API docs: http://127.0.0.1:8000/docs.

## Test

```powershell
cd backend
& "..\.venv\Scripts\python.exe" -m pytest -q
```

```powershell
cd frontend
$env:PATH='C:\Program Files\nodejs;' + $env:PATH
npm run build
```

## Database

SQLite is used by default at `backend/household_energy.db`. Set `DATABASE_URL` for PostgreSQL, for example:

```text
postgresql+psycopg://user:password@localhost:5432/household_energy
```

Back up SQLite with `Copy-Item household_energy.db household_energy-backup.db`. Restore by stopping the API and replacing the database file.
