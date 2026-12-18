# High-Level Design

## Architecture

The MVP uses a modular monolith: React frontend, FastAPI API, Pydantic schemas, SQLAlchemy repositories, calculation/optimisation engines, and SQLite locally (PostgreSQL compatible).

```mermaid
flowchart LR
  UI[React UI] --> API[FastAPI API]
  API --> SERVICES[Application Services]
  SERVICES --> ENGINES[Energy and Optimisation Engines]
  SERVICES --> ORM[SQLAlchemy Repositories]
  ORM --> DB[(SQLite or PostgreSQL)]
```

Historical analysis runs are immutable experiment records. Appliance and tariff values are stored as JSON snapshots when an analysis is created.
