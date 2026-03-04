"""
Address Book API - FastAPI application.
Responsibility: address_book

Endpoints: create, update, delete addresses; list all; list within distance.
"""

import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import Response
import uvicorn
from database import init_db
from models import (
    create_address,
    delete_address,
    get_address_by_id,
    get_addresses_within_radius_km,
    list_addresses,
    update_address,
)
from schemas import AddressCreate, AddressResponse, AddressUpdate

# Log directory (project root / logs)
LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "address_book.log"

# Configure logging: both file and stdout
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
logging.basicConfig(
    level=logging.INFO,
    format=LOG_FORMAT,
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize DB on startup."""
    init_db()
    logger.info("Address Book API started")
    yield
    logger.info("Address Book API shutting down")


app = FastAPI(
    title="Address Book API",
    description="Create, update, delete addresses with coordinates; query by distance.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
)


def _to_response(row: dict) -> AddressResponse:
    """Map DB row to response schema."""
    return AddressResponse(
        id=row["id"],
        label=row["label"],
        street=row["street"],
        city=row["city"],
        state=row["state"],
        postal_code=row["postal_code"],
        country=row["country"],
        latitude=row["latitude"],
        longitude=row["longitude"],
    )


@app.post("/addresses", response_model=AddressResponse)
def create_address_endpoint(data: AddressCreate):
    """Create a new address (with coordinates). Stored in SQLite and validated."""
    logger.info("POST /addresses - create address label=%s", data.label)
    row = create_address(data)
    logger.info("Created address id=%s", row["id"])
    return _to_response(row)


@app.get("/addresses", response_model=list[AddressResponse])
def list_addresses_endpoint(
    latitude: float | None = Query(None, ge=-90, le=90),
    longitude: float | None = Query(None, ge=-180, le=180),
    distance_km: float | None = Query(None, gt=0, le=20000),
):
    """
    List addresses. If latitude, longitude and distance_km are provided,
    return only addresses within that distance (km) from the given point.
    """
    if (latitude is None) != (longitude is None) or (
        (latitude is not None) and (distance_km is None)
    ):
        logger.warning("GET /addresses - invalid distance params lat=%s lon=%s distance_km=%s", latitude, longitude, distance_km)
        raise HTTPException(
            status_code=400,
            detail="Provide all of latitude, longitude and distance_km for distance filter.",
        )
    if latitude is not None and longitude is not None and distance_km is not None:
        logger.info("GET /addresses - within %.2f km of (%.4f, %.4f)", distance_km, latitude, longitude)
        rows = get_addresses_within_radius_km(latitude, longitude, distance_km)
    else:
        logger.info("GET /addresses - list all")
        rows = list_addresses()
    logger.info("GET /addresses - returning %s address(es)", len(rows))
    return [_to_response(r) for r in rows]


@app.get("/addresses/{address_id}", response_model=AddressResponse)
def get_address_endpoint(address_id: int):
    """Get a single address by id."""
    logger.info("GET /addresses/%s", address_id)
    row = get_address_by_id(address_id)
    if not row:
        logger.warning("GET /addresses/%s - not found", address_id)
        raise HTTPException(status_code=404, detail="Address not found")
    return _to_response(row)


@app.put("/addresses/{address_id}", response_model=AddressResponse)
def update_address_endpoint(address_id: int, data: AddressUpdate):
    """Update an existing address."""
    logger.info("PUT /addresses/%s", address_id)
    row = update_address(address_id, data)
    if not row:
        logger.warning("PUT /addresses/%s - not found", address_id)
        raise HTTPException(status_code=404, detail="Address not found")
    logger.info("Updated address id=%s", address_id)
    return _to_response(row)


@app.delete("/addresses/{address_id}", status_code=204)
def delete_address_endpoint(address_id: int):
    """Delete an address. Returns 204 No Content on success (no response body)."""
    logger.info("DELETE /addresses/%s", address_id)
    if not delete_address(address_id):
        logger.warning("DELETE /addresses/%s - not found", address_id)
        raise HTTPException(status_code=404, detail="Address not found")
    logger.info("Deleted address id=%s", address_id)
    return Response(status_code=204)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)