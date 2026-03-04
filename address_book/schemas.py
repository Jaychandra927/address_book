"""
Pydantic schemas for request/response validation.
Responsibility: address_book
"""

from pydantic import BaseModel, Field


class Coordinates(BaseModel):
    """Latitude and longitude for an address."""

    latitude: float = Field(..., ge=-90, le=90, description="Latitude (-90 to 90)")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude (-180 to 180)")


class AddressCreate(BaseModel):
    """Schema for creating an address."""

    label: str = Field(..., min_length=1, max_length=255, description="Short label for the address")
    street: str | None = Field(None, max_length=255)
    city: str | None = Field(None, max_length=100)
    state: str | None = Field(None, max_length=100)
    postal_code: str | None = Field(None, max_length=20)
    country: str | None = Field(None, max_length=100)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class AddressUpdate(BaseModel):
    """Schema for updating an address (all fields optional)."""

    label: str | None = Field(None, min_length=1, max_length=255)
    street: str | None = Field(None, max_length=255)
    city: str | None = Field(None, max_length=100)
    state: str | None = Field(None, max_length=100)
    postal_code: str | None = Field(None, max_length=20)
    country: str | None = Field(None, max_length=100)
    latitude: float | None = Field(None, ge=-90, le=90)
    longitude: float | None = Field(None, ge=-180, le=180)


class AddressResponse(BaseModel):
    """Schema for address in API responses."""

    id: int
    label: str
    street: str | None
    city: str | None
    state: str | None
    postal_code: str | None
    country: str | None
    latitude: float
    longitude: float

    class Config:
        from_attributes = True


class DistanceQueryParams(BaseModel):
    """Query parameters for finding addresses within a distance."""

    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    distance_km: float = Field(..., gt=0, le=20000, description="Radius in kilometres")
