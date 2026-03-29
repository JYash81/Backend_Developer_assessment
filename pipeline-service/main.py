from contextlib import contextmanager
import os

import requests
from fastapi import FastAPI, HTTPException, Query, Depends
from sqlalchemy import select, func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from pydantic import BaseModel, ConfigDict

from database import Base, engine, SessionLocal
from models.customer import Customer
from services.ingestion import run_customer_ingestion


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@postgres:5432/customer_db",
)


class CustomerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    customer_id: str
    first_name: str
    last_name: str
    email: str
    phone: str | None = None
    address: str | None = None
    date_of_birth: str | None = None
    account_balance: float | None = None
    created_at: str | None = None


class PaginatedCustomers(BaseModel):
    data: list[CustomerOut]
    total: int
    page: int
    limit: int


@contextmanager
def _get_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_db():
    with _get_session() as session:
        yield session


app = FastAPI(title="Customer Pipeline Service", version="1.0.0")


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/ingest")
def ingest():
    try:
        count = run_customer_ingestion(DATABASE_URL)
        return {"status": "success", "records_processed": count}
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"Failed to fetch data from mock server: {exc}")
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail=f"Database error: {exc}")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {exc}")


@app.get("/api/customers", response_model=PaginatedCustomers)
def list_customers(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    total = db.scalar(select(func.count()).select_from(Customer)) or 0
    stmt = select(Customer).order_by(Customer.customer_id).offset((page - 1) * limit).limit(limit)
    rows = db.execute(stmt).scalars().all()

    return {
        "data": rows,
        "total": total,
        "page": page,
        "limit": limit,
    }


@app.get("/api/customers/{customer_id}", response_model=CustomerOut)
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer
