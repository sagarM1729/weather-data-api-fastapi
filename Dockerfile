# ============================================
# DOCKERFILE FOR WEATHER API
# ============================================
# This file tells Docker how to build our application container.

# STEP 1: Choose the base image
FROM python:3.11-slim

# STEP 2: Set the working directory
WORKDIR /app

# STEP 3: Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# STEP 4: Install Python dependencies directly
RUN pip install --no-cache-dir \
    fastapi>=0.109.0 \
    uvicorn[standard]>=0.27.0 \
    sqlalchemy>=2.0.25 \
    psycopg2-binary>=2.9.9 \
    httpx>=0.26.0 \
    pydantic>=2.5.3

# STEP 5: Copy application code
COPY app/ ./app/

# STEP 6: Expose the port
EXPOSE 8000

# STEP 7: Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# STEP 8: Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
