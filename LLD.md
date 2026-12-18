# Low-Level Design

## Core classes/entities

- `Household`: household and tariff eligibility inputs.
- `Appliance`: appliance power, duration, flexibility, and schedule.
- `Tariff`: effective tariff period and ToD adjustment.
- `AnalysisRun`: baseline, optimised, and savings calculations.
- `Recommendation`: per-appliance schedule recommendation.

## Calculation flow

```mermaid
flowchart TD
  A[Load household appliances] --> B[Calculate daily kWh]
  B --> C[Calculate monthly kWh]
  C --> D[Find eligible tariff]
  D --> E[Calculate baseline cost]
  E --> F[Find flexible appliances]
  F --> G[Shift to cheaper feasible window]
  G --> H[Create recommendation and transaction]
  H --> I[Persist analysis snapshots]
```

Energy savings remain zero for tariff-only shifts. Financial savings compare baseline and optimised monthly tariff cost.
