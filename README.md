# AI_CODING_RATE OData Service

Flask-based OData service for reading AI coding rate data from SAP HANA database.

## Features

✅ **AC1:** Flask-based service implementation  
✅ **AC2:** Follows OData protocol  
✅ **AC3:** Service endpoint: `/odata/ai_srv/AI_CODING_RATE`  
✅ **AC4:** Metadata endpoint accessible at `/odata/ai_srv/$metadata`  
✅ **AC5:** Reads HANA DB connection parameters from `.env` file  
✅ **AC6:** Supports filtering by `TeamId`, `Year`, `Sprint`, `Wave`  
✅ **AC7:** Response property names match specification exactly (not uppercase)  
✅ **AC8:** Implemented using TDD (Test-Driven Development)  

## Project Structure

```
ai_coding_service/
├── app/
│   ├── __init__.py
│   └── service.py          # Main Flask service
├── tests/
│   ├── __init__.py
│   └── test_ai_coding_service.py  # TDD test suite
├── .env.example            # Environment variables template
├── .gitignore
├── pytest.ini              # Pytest configuration
├── requirements.txt        # Python dependencies
└── README.md
```

## Setup

### 1. Install Dependencies

```bash
cd ai_coding_service
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and fill in your HANA DB credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```env
HANA_HOST=your-hana-host.hana.ondemand.com
HANA_PORT=443
HANA_USER=your_username
HANA_PASSWORD=your_password
HANA_SCHEMA=your_schema
HANA_ENCRYPT=true

FLASK_ENV=development
FLASK_DEBUG=True
SERVICE_BASE_URL=http://localhost:5000
```

### 3. Run Tests (TDD)

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test class
pytest tests/test_ai_coding_service.py::TestMetadataEndpoint -v

# Run verbose with output
pytest -v -s
```

### 4. Run the Service

```bash
python app/service.py
```

The service will be available at `http://localhost:5000`

## API Endpoints

### Service Document
```
GET http://localhost:5000/odata/ai_srv
```

### Metadata
```
GET http://localhost:5000/odata/ai_srv/$metadata
```

### Get All Records
```
GET http://localhost:5000/odata/ai_srv/AI_CODING_RATE
```

### Filter Examples

**Filter by TeamId:**
```
GET http://localhost:5000/odata/ai_srv/AI_CODING_RATE?$filter=TeamId eq 'note'
```

**Filter by Year:**
```
GET http://localhost:5000/odata/ai_srv/AI_CODING_RATE?$filter=Year eq '2018'
```

**Filter by Sprint:**
```
GET http://localhost:5000/odata/ai_srv/AI_CODING_RATE?$filter=Sprint eq 'S1'
```

**Filter by Wave:**
```
GET http://localhost:5000/odata/ai_srv/AI_CODING_RATE?$filter=Wave eq 'W6'
```

**Multiple Filters:**
```
GET http://localhost:5000/odata/ai_srv/AI_CODING_RATE?$filter=TeamId eq 'note' and Year eq '2018'
```

## Response Format

```json
{
  "d": {
    "results": [
      {
        "__metadata": {
          "id": "http://localhost:5000/odata/ai_srv/AI_CODING_RATE(TeamId='note',Year='2018',Sprint='',Wave='W6')",
          "uri": "http://localhost:5000/odata/ai_srv/AI_CODING_RATE(TeamId='note',Year='2018',Sprint='',Wave='W6')",
          "type": "AI_SRV.AI_CODING_RATE"
        },
        "TeamId": "note",
        "Year": "2018",
        "Sprint": "",
        "StartDate": "20180706",
        "EndDate": "20180819",
        "Wave": "W6",
        "Unit": "HR",
        "Capacity": "726",
        "Complete": "0",
        "Maintenance": "92",
        "Bug": "92.0",
        "CodingTask": 26,
        "AICodingTask": 3,
        "TDDTask": 10,
        "SprintComment": "",
        "Analysis": "0"
      }
    ]
  }
}
```

## Database Schema

The service expects a HANA table `AI_CODING_RATE` with the following columns:

- `TEAMID` (String)
- `YEAR` (String)
- `SPRINT` (String)
- `STARTDATE` (String)
- `ENDDATE` (String)
- `WAVE` (String)
- `UNIT` (String)
- `CAPACITY` (String)
- `COMPLETE` (String)
- `MAINTENANCE` (String)
- `BUG` (String)
- `CODINGTASK` (Integer)
- `AICODINGTASK` (Integer)
- `TDDTASK` (Integer)
- `SPRINTCOMMENT` (String)
- `ANALYSIS` (String)

## Testing

The project follows TDD principles. Tests are organized into:

- **TestMetadataEndpoint**: Tests for OData metadata
- **TestServiceEndpoint**: Tests for main service endpoint
- **TestFiltering**: Tests for filter functionality
- **TestDatabaseConnection**: Tests for database connection logic

All tests use mocking to avoid requiring a real HANA database during development.

## Development

### Running in Development Mode

```bash
export FLASK_ENV=development
export FLASK_DEBUG=True
python app/service.py
```

### Adding New Filters

To add support for additional filter fields:

1. Update the `field_mapping` in `parse_odata_filter()` function
2. Add corresponding test cases in `TestFiltering` class
3. Run tests to verify

### Error Handling

The service returns proper HTTP status codes:
- `200 OK` - Successful request
- `500 Internal Server Error` - Database or processing error

Error responses follow this format:
```json
{
  "error": {
    "code": "InternalError",
    "message": "Error description"
  }
}
```

## Deployment

For production deployment:

1. Set `FLASK_ENV=production` in `.env`
2. Use a production WSGI server (e.g., Gunicorn):
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app.service:app
   ```

## License

Internal SAP project

## Support

For issues or questions, contact the development team.
