"""
Main Application Module
=======================
This is the entry point of our Weather Data API.

FastAPI Features Used:
- Automatic API documentation (Swagger UI at /docs)
- Request validation with Pydantic
- Dependency injection for database sessions
- Async/await for non-blocking operations
"""

from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

# Import our modules
from app.database import engine, get_db, Base
from app.models import WeatherData
from app.schemas import (
    WeatherCollectRequest,
    WeatherCollectResponse,
    WeatherDataResponse,
    HealthResponse
)
from app.weather_service import fetch_weather_from_api, save_weather_data


# ============================================
# CREATE DATABASE TABLES
# ============================================
# This creates all tables defined in our models
# If tables already exist, this does nothing

Base.metadata.create_all(bind=engine)


# ============================================
# CREATE FASTAPI APPLICATION
# ============================================

app = FastAPI(
    title="Weather Data API",
    description="""
    A beginner-friendly API for collecting and querying historical weather data.
    
    ## Features
    - Collect weather data from Open-Meteo API (no API key needed!)
    - Store data in PostgreSQL database
    - Query weather data by city
    - Get historical data with date filters
    
    ## Endpoints
    - `GET /health` - Check if the API is running
    - `POST /weather/collect` - Collect weather data for a city
    - `GET /weather/{city}` - Get latest weather for a city
    - `GET /weather/{city}/history` - Get historical data with date filters
    """,
    version="1.0.0"
)


# ============================================
# HEALTH CHECK ENDPOINT
# ============================================

@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check():
    """
    Health Check Endpoint
    ---------------------
    Returns {"status": "ok"} if the API is running.
    
    This is used by Docker to check if the container is healthy.
    """
    return {"status": "ok"}


# ============================================
# COLLECT WEATHER DATA ENDPOINT
# ============================================

@app.post("/weather/collect", response_model=WeatherCollectResponse, tags=["Weather"])
async def collect_weather(
    request: WeatherCollectRequest,
    db: Session = Depends(get_db)
):
    """
    Collect Weather Data
    --------------------
    Fetches historical weather data from Open-Meteo API and saves it to the database.
    
    **Request Body:**
    - `city`: Name of the city (e.g., "Mumbai")
    - `latitude`: Latitude coordinate (e.g., 19.07)
    - `longitude`: Longitude coordinate (e.g., 72.87)
    - `start_date`: Start date in YYYY-MM-DD format
    - `end_date`: End date in YYYY-MM-DD format
    
    **Example:**
    ```json
    {
        "city": "Mumbai",
        "latitude": 19.07,
        "longitude": 72.87,
        "start_date": "2020-01-01",
        "end_date": "2020-01-10"
    }
    ```
    """
    try:
        # Step 1: Fetch data from Open-Meteo API
        api_response = await fetch_weather_from_api(
            latitude=request.latitude,
            longitude=request.longitude,
            start_date=request.start_date,
            end_date=request.end_date
        )
        
        # Step 2: Save the data to our database
        records_saved = save_weather_data(
            db=db,
            city=request.city,
            latitude=request.latitude,
            longitude=request.longitude,
            api_response=api_response
        )
        
        return WeatherCollectResponse(
            message=f"Successfully collected weather data for {request.city}",
            city=request.city,
            records_saved=records_saved
        )
        
    except Exception as e:
        # If anything goes wrong, return a 500 error
        raise HTTPException(status_code=500, detail=f"Error collecting weather data: {str(e)}")


# ============================================
# GET LATEST WEATHER ENDPOINT
# ============================================

@app.get("/weather/{city}", response_model=WeatherDataResponse, tags=["Weather"])
def get_latest_weather(
    city: str,
    db: Session = Depends(get_db)
):
    """
    Get Latest Weather
    ------------------
    Returns the most recent weather data record for a city.
    
    **Path Parameter:**
    - `city`: Name of the city (e.g., "Mumbai")
    
    **Example:**
    ```
    GET /weather/Mumbai
    ```
    """
    # Query the database for the latest record for this city
    # order_by(desc(timestamp)): Sort by timestamp, newest first
    # first(): Get only the first result
    weather = db.query(WeatherData).filter(
        WeatherData.city.ilike(city)  # Case-insensitive search
    ).order_by(desc(WeatherData.timestamp)).first()
    
    if not weather:
        raise HTTPException(
            status_code=404,
            detail=f"No weather data found for city: {city}"
        )
    
    return weather


# ============================================
# GET WEATHER HISTORY ENDPOINT
# ============================================

@app.get("/weather/{city}/history", response_model=List[WeatherDataResponse], tags=["Weather"])
def get_weather_history(
    city: str,
    start_date: Optional[str] = Query(
        None,
        description="Filter by start date (YYYY-MM-DD)",
        pattern=r"^\d{4}-\d{2}-\d{2}$"
    ),
    end_date: Optional[str] = Query(
        None,
        description="Filter by end date (YYYY-MM-DD)",
        pattern=r"^\d{4}-\d{2}-\d{2}$"
    ),
    limit: int = Query(100, ge=1, le=1000, description="Maximum records to return"),
    db: Session = Depends(get_db)
):
    """
    Get Weather History
    -------------------
    Returns historical weather data for a city with optional date filters.
    
    **Path Parameter:**
    - `city`: Name of the city (e.g., "Mumbai")
    
    **Query Parameters:**
    - `start_date`: (Optional) Filter records from this date
    - `end_date`: (Optional) Filter records until this date
    - `limit`: (Optional) Maximum number of records to return (default: 100)
    
    **Examples:**
    ```
    GET /weather/Mumbai/history
    GET /weather/Mumbai/history?start_date=2020-01-02
    GET /weather/Mumbai/history?start_date=2020-01-01&end_date=2020-01-05
    GET /weather/Mumbai/history?limit=50
    ```
    """
    # Start building the query
    query = db.query(WeatherData).filter(
        WeatherData.city.ilike(city)  # Case-insensitive search
    )
    
    # Add date filters if provided
    if start_date:
        start_datetime = datetime.strptime(start_date, "%Y-%m-%d")
        query = query.filter(WeatherData.timestamp >= start_datetime)
    
    if end_date:
        end_datetime = datetime.strptime(end_date, "%Y-%m-%d")
        # Add 1 day to include the entire end date
        end_datetime = end_datetime.replace(hour=23, minute=59, second=59)
        query = query.filter(WeatherData.timestamp <= end_datetime)
    
    # Order by timestamp and limit results
    weather_list = query.order_by(WeatherData.timestamp).limit(limit).all()
    
    if not weather_list:
        raise HTTPException(
            status_code=404,
            detail=f"No weather data found for city: {city}"
        )
    
    return weather_list


# ============================================
# ROOT ENDPOINT
# ============================================

@app.get("/", tags=["Root"])
def root():
    """
    Root Endpoint
    -------------
    Welcomes users and points them to the documentation.
    """
    return {
        "message": "Welcome to the Weather Data API!",
        "documentation": "/docs",
        "health_check": "/health"
    }
