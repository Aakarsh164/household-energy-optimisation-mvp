# Entity Relationship Diagram

```mermaid
erDiagram
  HOUSEHOLDS ||--o{ APPLIANCES : owns
  HOUSEHOLDS ||--o{ ANALYSIS_RUNS : has
  HOUSEHOLDS ||--o{ CONSUMPTION_READINGS : submits
  HOUSEHOLDS ||--o{ HOUSEHOLD_FEEDBACK : provides
  TARIFFS ||--o{ ANALYSIS_RUNS : applies
  ANALYSIS_RUNS ||--o{ RECOMMENDATIONS : contains
  APPLIANCES ||--o{ RECOMMENDATIONS : may_generate

  HOUSEHOLDS {int id PK string household_code UK string state string discom}
  APPLIANCES {int id PK int household_id FK string appliance_type float rated_power}
  TARIFFS {int id PK string state string discom float base_energy_rate}
  ANALYSIS_RUNS {int id PK int household_id FK int tariff_id FK float baseline_monthly_cost}
  RECOMMENDATIONS {int id PK int analysis_id FK int appliance_id FK string recommendation_type}
  CONSUMPTION_READINGS {int id PK int household_id FK float meter_reading_kwh}
  HOUSEHOLD_FEEDBACK {int id PK int household_id FK int analysis_id FK bool recommendation_followed}
```
