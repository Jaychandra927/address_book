"""
Data access and CRUD operations for addresses.
Responsibility: address_book
"""

import logging
from typing import Any

from database import get_db
from schemas import AddressCreate, AddressUpdate
from utils import haversine_distance_km

logger = logging.getLogger(__name__)


def _row_to_dict(row: Any) -> dict:
    """Convert sqlite3.Row to dict."""
    return dict(row) if row else None


def create_address(data: AddressCreate) -> dict:
    """Insert a new address and return it with id."""
    with get_db() as conn:
        cur = conn.execute(
            """
            INSERT INTO addresses (label, street, city, state, postal_code, country, latitude, longitude)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data.label,
                data.street,
                data.city,
                data.state,
                data.postal_code,
                data.country,
                data.latitude,
                data.longitude,
            ),
        )
        row_id = cur.lastrowid
        conn.execute(
            "UPDATE addresses SET updated_at = datetime('now') WHERE id = ?",
            (row_id,),
        )
        row = conn.execute("SELECT * FROM addresses WHERE id = ?", (row_id,)).fetchone()
        out = _row_to_dict(row)
        logger.info("Created address id=%s label=%s", row_id, data.label)
        return out


def get_address_by_id(address_id: int) -> dict | None:
    """Fetch a single address by id."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM addresses WHERE id = ?", (address_id,)).fetchone()
        return _row_to_dict(row)


def list_addresses() -> list[dict]:
    """Return all addresses."""
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM addresses ORDER BY id").fetchall()
        return [_row_to_dict(r) for r in rows]


def update_address(address_id: int, data: AddressUpdate) -> dict | None:
    """Update an address; return updated row or None if not found."""
    existing = get_address_by_id(address_id)
    if not existing:
        return None

    # Build dynamic update from non-None fields
    updates = []
    values = []
    if data.label is not None:
        updates.append("label = ?")
        values.append(data.label)
    if data.street is not None:
        updates.append("street = ?")
        values.append(data.street)
    if data.city is not None:
        updates.append("city = ?")
        values.append(data.city)
    if data.state is not None:
        updates.append("state = ?")
        values.append(data.state)
    if data.postal_code is not None:
        updates.append("postal_code = ?")
        values.append(data.postal_code)
    if data.country is not None:
        updates.append("country = ?")
        values.append(data.country)
    if data.latitude is not None:
        updates.append("latitude = ?")
        values.append(data.latitude)
    if data.longitude is not None:
        updates.append("longitude = ?")
        values.append(data.longitude)

    if not updates:
        return existing

    updates.append("updated_at = datetime('now')")
    values.append(address_id)

    with get_db() as conn:
        conn.execute(
            f"UPDATE addresses SET {', '.join(updates)} WHERE id = ?",
            values,
        )
        row = conn.execute("SELECT * FROM addresses WHERE id = ?", (address_id,)).fetchone()
        logger.info("Updated address id=%s", address_id)
        return _row_to_dict(row)


def delete_address(address_id: int) -> bool:
    """Delete an address; return True if deleted, False if not found."""
    existing = get_address_by_id(address_id)
    if not existing:
        return False
    with get_db() as conn:
        conn.execute("DELETE FROM addresses WHERE id = ?", (address_id,))
        logger.info("Deleted address id=%s", address_id)
        return True


def get_addresses_within_radius_km(
    latitude: float, longitude: float, distance_km: float
) -> list[dict]:
    """Return addresses within distance_km of the given coordinates."""
    all_addresses = list_addresses()
    result = []
    for addr in all_addresses:
        dist = haversine_distance_km(
            latitude, longitude,
            addr["latitude"], addr["longitude"],
        )
        if dist <= distance_km:
            result.append(addr)
    return result
