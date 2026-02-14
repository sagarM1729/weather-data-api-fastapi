"""
Pydantic Schemas Module
=======================
This file defines the data shapes (schemas) for our API requests and responses.

What is Pydantic?
- A library for data validation
- It checks if the data sent to our API is correct
- If data is wrong, it automatically returns helpful error messages
"""

from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, List


# ============================================
# REQUEST SCHEMAS (What clients send to us)
# ============================================

class WeatherCollectRequest(BaseModel):
    """
    Schema for POST /weather/collect endpoint.
    
    Clients send this data to ask us to collect weather for a city.
    
    Example JSON:
    {
        "city": "Mumbai",
        "latitude": 19.07,
        "longitude": 72.87,
        "start_date": "2020-01-01",
        "end_date": "2020-01-10"
    }
    """
    city: str = Field(..., min_length=1, max_length=100, description="Name of the city")
    latitude: float = Field(..., ge=-90, le=90, description="Latitude (-90 to 90)")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude (-180 to 180)")
    start_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="Start date (YYYY-MM-DD)")
    end_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="End date (YYYY-MM-DD)")
    
    class Config:
        # Example for Swagger UI documentation
        json_schema_extra = {
            "example": {
                "city": "Mumbai",
                "latitude": 19.07,
                "longitude": 72.87,
                "start_date": "2020-01-01",
                "end_date": "2020-01-10"
            }
        }


# ============================================
# RESPONSE SCHEMAS (What we send back to clients)
# ============================================

class WeatherDataResponse(BaseModel):
    """
    Schema for a single weather data record.
    
    This is what we return when someone asks for weather data.
    """
    id: int
    city: str
    latitude: float
    longitude: float
    timestamp: datetime
    temperature: float
    created_at: datetime
    
    class Config:
        # This allows Pydantic to work with SQLAlchemy models
        from_attributes = True


class WeatherCollectResponse(BaseModel):
    """
    Response after collecting weather data.
    
    Tells the client how many records were saved.
    """
    message: str
    city: str
    records_saved: int


class HealthResponse(BaseModel):
    """
    Response for health check endpoint.
    
    Simple status message to confirm API is running.
    """
    status: str
    
    class Config:
        json_schema_extra = {
            "example": {"status": "ok"}
        }
