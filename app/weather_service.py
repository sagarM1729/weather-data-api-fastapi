"""
Weather Service Module
======================
This file contains the business logic for fetching weather data
from the Open-Meteo API and saving it to our database.

Open-Meteo API:
- Free, no API key required!
- Provides historical weather data
- Documentation: https://open-meteo.com/en/docs
"""

from datetime import datetime
import httpx
from sqlalchemy.orm import Session
from app.models import WeatherData


# The base URL for Open-Meteo Archive API
OPEN_METEO_URL = "https://archive-api.open-meteo.com/v1/archive"


async def fetch_weather_from_api(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str
) -> dict:
    """
    Fetch historical weather data from Open-Meteo API.
    
    Parameters:
    -----------
    latitude : float
        Geographic latitude (e.g., 19.07 for Mumbai)
    longitude : float
        Geographic longitude (e.g., 72.87 for Mumbai)
    start_date : str
        Start date in YYYY-MM-DD format
    end_date : str
        End date in YYYY-MM-DD format
    
    Returns:
    --------
    dict : JSON response from Open-Meteo API
    
    Example API URL:
    https://archive-api.open-meteo.com/v1/archive?latitude=19.07&longitude=72.87&start_date=2020-01-01&end_date=2020-01-10&hourly=temperature_2m
    """
    
    # Build the parameters for our API request
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "hourly": "temperature_2m"  # We want hourly temperature at 2 meters height
    }
    
    # Use httpx to make an async HTTP request
    # async with: Properly manages the HTTP client lifecycle
    async with httpx.AsyncClient() as client:
        print(f"Fetching weather data from Open-Meteo API...")
        print(f"   URL: {OPEN_METEO_URL}")
        print(f"   Params: {params}")
        
        # Make the GET request
        response = await client.get(OPEN_METEO_URL, params=params, timeout=30.0)
        
        # Raise an error if the request failed
        response.raise_for_status()
        
        print(f"Successfully fetched data!")
        return response.json()


def save_weather_data(
    db: Session,
    city: str,
    latitude: float,
    longitude: float,
    api_response: dict
) -> int:
    """
    Save weather data from API response to the database.
    
    Parameters:
    -----------
    db : Session
        SQLAlchemy database session
    city : str
        Name of the city
    latitude : float
        Geographic latitude
    longitude : float
        Geographic longitude
    api_response : dict
        JSON response from Open-Meteo API
    
    Returns:
    --------
    int : Number of records saved
    """
    
    # Extract hourly data from API response
    hourly_data = api_response.get("hourly", {})
    timestamps = hourly_data.get("time", [])         # List of datetime strings
    temperatures = hourly_data.get("temperature_2m", [])  # List of temperatures
    
    print(f"Saving {len(timestamps)} weather records for {city}...")
    
    records_saved = 0
    
    # Loop through each timestamp and temperature pair
    for timestamp_str, temperature in zip(timestamps, temperatures):
        # Skip if temperature is None (missing data)
        if temperature is None:
            continue
        
        # Convert timestamp string to Python datetime
        # Format: "2020-01-01T00:00" -> datetime object
        timestamp = datetime.fromisoformat(timestamp_str)
        
        # Create a new WeatherData object
        weather_record = WeatherData(
            city=city,
            latitude=latitude,
            longitude=longitude,
            timestamp=timestamp,
            temperature=temperature
        )
        
        # Add the record to the session (not saved yet)
        db.add(weather_record)
        records_saved += 1
    
    # Commit all records to the database at once (much faster!)
    db.commit()
    
    print(f"Saved {records_saved} records to database!")
    return records_saved
