"""
Database Configuration Module
============================
This file sets up the connection to PostgreSQL using SQLAlchemy.

Key Concepts:
- SQLAlchemy: A Python library to work with databases
- Engine: The connection to the database
- Session: A way to talk to the database (like a conversation)          
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# ============================================
# DATABASE URL CONFIGURATION
# ============================================
# Format: postgresql://username:password@host:port/database_name
# We use environment variables for security (don't hardcode passwords!)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/weatherdb"
)

# ============================================
# CREATE DATABASE ENGINE
# ============================================
# The engine is like a factory that creates database connections
# pool_pre_ping=True: Check if connection is alive before using it

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# ============================================
# CREATE SESSION FACTORY
# ============================================
# SessionLocal is a class that creates new database sessions
# autocommit=False: We manually control when to save changes
# autoflush=False: We manually control when to flush changes

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ============================================
# CREATE BASE CLASS FOR MODELS
# ============================================
# All our database models will inherit from this Base class

Base = declarative_base()


# ============================================
# DEPENDENCY FUNCTION
# ============================================
def get_db():
    """
    This function creates a database session for each API request.
    
    How it works:
    1. Creates a new session (db)
    2. Gives it to the API endpoint (yield)
    3. Closes the session when the API request is done (finally)
    
    This is called a "dependency" in FastAPI.
    """
    db = SessionLocal()
    try:
        yield db  # Give the session to the endpoint
    finally:
        db.close()  # Always close the session when done!
