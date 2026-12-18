# API Documentation

Interactive OpenAPI documentation is available at `/docs`.

## Household

- `POST /api/households`
- `GET /api/households`
- `GET /api/households/{id}`
- `PUT /api/households/{id}`
- `DELETE /api/households/{id}`

## Appliances

- `POST /api/households/{id}/appliances`
- `GET /api/households/{id}/appliances`
- `PUT /api/appliances/{id}`
- `DELETE /api/appliances/{id}`

## Tariffs and analysis

- `GET /api/tariffs`
- `GET /api/tariffs/eligible`
- `POST /api/tariffs`
- `POST /api/households/{id}/analyse`
- `GET /api/households/{id}/analyses`
- `GET /api/analyses/{analysis_id}`

## Feedback and readings

- `POST /api/analyses/{analysis_id}/feedback`
- `POST /api/households/{id}/readings`
- `GET /api/households/{id}/readings`
