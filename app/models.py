"""
Database Models Module
======================
This file defines our database tables using SQLAlchemy ORM.

What is ORM?
- ORM = Object Relational Mapping
- It lets us use Python classes to represent database tables
- Each instance of a class = one row in the table
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime
from app.database import Base


class WeatherData(Base):
    """
    WeatherData Model
    =================
    This class represents the 'weather_data' table in PostgreSQL.
    
    Each row stores weather information for a specific city at a specific time.
    """
    
    # The name of the table in the database
    __tablename__ = "weather_data"
    
    # ============================================
    # TABLE COLUMNS
    # ============================================
    
    # Primary Key - unique identifier for each row
    # autoincrement: PostgreSQL automatically assigns IDs (1, 2, 3, ...)
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # City name (e.g., "Mumbai", "Delhi")
    # String(100): Text up to 100 characters
    # nullable=False: This field is REQUIRED (cannot be empty)
    city = Column(String(100), nullable=False, index=True)
    
    # Geographic coordinates
    # Float: Decimal numbers for latitude and longitude
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    
    # When this weather reading was taken
    # DateTime: Stores date and time together
    timestamp = Column(DateTime, nullable=False, index=True)
    
    # Temperature in Celsius
    temperature = Column(Float, nullable=False)
    
    # When we saved this record to our database
    # default=datetime.utcnow: Automatically set to current time
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        """
        How this object looks when printed (for debugging).
        Example: <WeatherData Mumbai 25.5°C at 2020-01-01 12:00:00>
        """
        return f"<WeatherData {self.city} {self.temperature}°C at {self.timestamp}>"
