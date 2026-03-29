# Backend Developer Technical Assessment

A Docker-based data pipeline with:

- **Flask mock server** on port `5000`
- **FastAPI ingestion service** on port `8000`
- **PostgreSQL** on port `5432`

## Flow

`Flask JSON API -> FastAPI ingest -> PostgreSQL -> FastAPI response`

## Requirements

- Docker Desktop running
- Python 3.10+
- Git
- Docker Compose

## Run

```bash
docker-compose up -d --build
```

## Test

### Flask mock server

```bash
curl "http://localhost:5000/api/customers?page=1&limit=5"
curl "http://localhost:5000/api/customers/CUST0001"
curl "http://localhost:5000/api/health"
```

### Ingest data

```bash
curl -X POST "http://localhost:8000/api/ingest"
```

### Query customers from PostgreSQL

```bash
curl "http://localhost:8000/api/customers?page=1&limit=5"
curl "http://localhost:8000/api/customers/CUST0001"
curl "http://localhost:8000/api/health"
```

## Notes

- Customer data is loaded from `mock-server/data/customers.json`
- Pagination is supported in both APIs
- Missing customers return `404`
- The ingestion service uses `dlt` merge loading with `primary_key="customer_id"` so repeated ingestions update existing rows instead of duplicating them.
