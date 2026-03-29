from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any

import dlt
import requests


MOCK_SERVER_URL = "http://mock-server:5000"


def _parse_customer(record: dict[str, Any]) -> dict[str, Any]:
    parsed = dict(record)
    if parsed.get("date_of_birth"):
        parsed["date_of_birth"] = datetime.strptime(parsed["date_of_birth"], "%Y-%m-%d").date()
    if parsed.get("created_at"):
        parsed["created_at"] = datetime.fromisoformat(parsed["created_at"])
    if parsed.get("account_balance") is not None:
        parsed["account_balance"] = Decimal(str(parsed["account_balance"]))
    return parsed


def fetch_all_customers(page_size: int = 100) -> list[dict[str, Any]]:
    customers: list[dict[str, Any]] = []
    page = 1

    while True:
        response = requests.get(
            f"{MOCK_SERVER_URL}/api/customers",
            params={"page": page, "limit": page_size},
            timeout=15,
        )
        response.raise_for_status()
        payload = response.json()
        batch = payload.get("data", [])
        customers.extend(batch)

        total = payload.get("total", 0)
        if len(customers) >= total or not batch:
            break

        page += 1

    return customers


@dlt.resource(name="customers", primary_key="customer_id", write_disposition="merge")
def customers_resource(records):
    for record in records:
        yield _parse_customer(record)


def run_customer_ingestion(database_url: str) -> int:
    records = fetch_all_customers()

    pipeline = dlt.pipeline(
        pipeline_name="customers_pipeline",
        destination=dlt.destinations.postgres(database_url),
        dataset_name="public",
    )

    pipeline.run(customers_resource(records), table_name="customers", write_disposition="merge")
    return len(records)
