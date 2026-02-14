# Weather Data API

A **beginner-friendly** Weather Data API built with FastAPI, PostgreSQL, and Docker.

This project demonstrates how to build a production-ready REST API that collects and serves weather data from external APIs.

## ✨ Features

- 🌦️ **Fetch real-time weather data** from Open-Meteo (free, no API key required)
- 💾 **Persistent storage** with PostgreSQL
- 📊 **Historical data tracking** with queryable archives
- 🏥 **Health monitoring** with status endpoints
- 📚 **Auto-generated API docs** with Swagger UI
- 🐳 **Containerized** for easy deployment
- 🔄 **Docker Compose** for multi-container orchestration

##  What You'll Learn


- Build REST APIs with FastAPI
- Connect to PostgreSQL using SQLAlchemy
- Fetch data from external APIs (Open-Meteo)
- Containerize applications with Docker
- Orchestrate multi-container apps with Docker Compose

## Prerequisites

- **Docker** and **Docker Compose** installed
- Basic knowledge of REST APIs and terminal commands
- No API keys needed (Open-Meteo is free and public)

## Tech Stack

| Component | Technology |
|-----------|-----------|
| **Framework** | FastAPI (Python 3.9+) |
| **Database** | PostgreSQL 13 |
| **ORM** | SQLAlchemy |
| **Validation** | Pydantic |
| **Weather Data** | Open-Meteo API |
| **Containerization** | Docker & Docker Compose |

## Project Structure


```
weather-api/
├── app/
│   ├── __init__.py        # Package marker
│   ├── database.py        # Database connection setup
│   ├── models.py          # SQLAlchemy models (database tables)
│   ├── schemas.py         # Pydantic schemas (request/response validation)
│   ├── weather_service.py # Business logic (API calls, data saving)
│   └── main.py            # FastAPI application (endpoints)
├── Dockerfile             # Instructions to build the API container
├── docker-compose.yml     # Multi-container orchestration
├── pyproject.toml         # Python project dependencies
└── README.md              # This file!
```

## Quick Start

### Step 1: Make sure Docker is installed

Check if Docker is running:
```bash
docker --version
docker-compose --version
```

### Step 2: Build and start the containers

```bash
cd weather-api
docker-compose up --build
```

You'll see logs from both PostgreSQL and the API. Wait until you see:
```
weather-api  | INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 3: Test the API!

Open a new terminal and run these commands:

#### Test Health Check
```bash
curl http://localhost:8000/health
```
Expected: `{"status":"ok"}`

#### Collect Weather Data
```bash
curl -X POST http://localhost:8000/weather/collect -H "Content-Type: application/json" -d "{\"city\": \"Mumbai\", \"latitude\": 19.07, \"longitude\": 72.87, \"start_date\": \"2020-01-01\", \"end_date\": \"2020-01-10\"}"
```
Expected: `{"message":"Successfully collected weather data for Mumbai","city":"Mumbai","records_saved":240}`

#### Get Latest Weather
```bash
curl http://localhost:8000/weather/Mumbai
```

#### Get Weather History
```bash
curl "http://localhost:8000/weather/Mumbai/history?start_date=2020-01-02&limit=5"
```

## API Documentation (Swagger UI)

Visit: **http://localhost:8000/docs** for interactive API documentation.

You can also view **ReDoc** at: **http://localhost:8000/redoc**

### Features:
- 🔍 See all available endpoints
- ⚡ Try out API calls directly in the browser
- 📋 View request/response schemas
- 🧪 Test with different parameters


## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check - verify API is running |
| POST | `/weather/collect` | Collect weather data from Open-Meteo API |
| GET | `/weather/{city}` | Get latest weather data for a city |
| GET | `/weather/{city}/history` | Get historical weather data with date filters |

### Request/Response Examples

**Collect Weather Data:**
```json
POST /weather/collect
{
  "city": "Mumbai",
  "latitude": 19.07,
  "longitude": 72.87,
  "start_date": "2020-01-01",
  "end_date": "2020-01-31"
}
```

**Response:**
```json
{
  "message": "Successfully collected weather data for Mumbai",
  "city": "Mumbai",
  "records_saved": 248
}
```


## Data Persistence

Your data is stored in a Docker volume (`postgres_data`), which means:

1. Stop the containers: `Ctrl+C` or `docker-compose down`
2. Start them again: `docker-compose up`
3. Your data is still there!

To **delete all data** and start fresh:
```bash
docker-compose down -v  # -v removes volumes
```

## Troubleshooting

### "Connection refused" error
- PostgreSQL needs a few seconds to start up
- Wait 5-10 seconds after running `docker-compose up` and try again

### "Port already in use" (ports 5432 or 8000)
Stop any other services using these ports:
```bash
docker-compose down
```

### View container logs for debugging
```bash
docker-compose logs api          # API logs only
docker-compose logs postgres     # Database logs only
docker-compose logs -f           # Follow all logs in real-time
docker-compose logs --tail 50    # Last 50 lines
```

### "Database connection timeout"
- Ensure PostgreSQL container is running: `docker-compose ps`
- Check database logs: `docker-compose logs postgres`
- Restart containers: `docker-compose down && docker-compose up --build`


## Example Cities

| City | Latitude | Longitude |
|------|----------|-----------|
| Mumbai | 19.07 | 72.87 |
| Delhi | 28.61 | 77.23 |
| Bangalore | 12.97 | 77.59 |
| Chennai | 13.08 | 80.27 |
| Kolkata | 22.57 | 88.36 |
| New York | 40.71 | -74.01 |
| London | 51.51 | -0.13 |
| Tokyo | 35.68 | 139.69 |

## 🚀 Next Steps

After running the API successfully:

1. **Explore the code** - Review the source files to understand the architecture
2. **Extend the functionality** - Add more endpoints or query parameters
3. **Add authentication** - Implement JWT or API key auth if needed
4. **Deploy** - Push to production (AWS, Azure, GCP, etc.)
5. **Monitor** - Add logging and monitoring tools

## Learning Resources


- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Tutorial](https://docs.sqlalchemy.org/en/20/tutorial/)
- [Docker Getting Started](https://docs.docker.com/get-started/)
- [Open-Meteo API Docs](https://open-meteo.com/en/docs)

---

## License

This project is open source and available under the MIT License.
