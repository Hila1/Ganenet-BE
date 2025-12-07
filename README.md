# Ganenet Backend API

Backend API for "גן שלי" (My Kindergarten) management web application.

## Tech Stack

- **Python 3.11+**
- **FastAPI** - Modern, fast web framework
- **SQLAlchemy** - ORM for database operations
- **Alembic** - Database migrations
- **MySQL** - Database
- **JWT** - Authentication
- **Pydantic** - Data validation

## Project Structure

```
Ganenet-BE/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Application configuration
│   ├── database/               # Database connection and base models
│   ├── auth/                   # Authentication module
│   ├── modules/                # Business logic modules
│   │   ├── children/           # Children management
│   │   ├── yearly/             # Yearly events (TODO)
│   │   ├── monthly/            # Monthly events (TODO)
│   │   ├── weekly/             # Weekly plans (TODO)
│   │   ├── daily/              # Daily logs (TODO)
│   │   ├── meetings/           # Parent meetings (TODO)
│   │   ├── payments/           # Payments (TODO)
│   │   └── settings/           # Settings (TODO)
│   └── utils/                  # Utility modules
│       ├── hebrew_dates.py     # Hebrew date conversion
│       └── csv_import.py        # CSV import functionality
├── alembic/                    # Database migrations
├── tests/                      # Unit tests
└── requirements.txt            # Python dependencies
```

## Setup

### 1. Prerequisites

- Python 3.11 or higher
- MySQL 8.0 or higher
- pip (Python package manager)

### 2. Installation

```bash
# Clone the repository
cd Ganenet-BE

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Setup

```bash
# Create MySQL database
mysql -u root -p
CREATE DATABASE ganenet_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;

# Copy environment file
cp .env.example .env

# Edit .env with your database credentials
```

### 4. Environment Variables

Edit `.env` file with your configuration:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=ganenet_db

SECRET_KEY=your-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

### 5. Run Migrations

```bash
# Initialize Alembic (if not already done)
alembic init alembic

# Create initial migration
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

### 6. Run the Server

```bash
# Development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production server
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

API documentation (Swagger UI): `http://localhost:8000/docs`

## API Endpoints

### Authentication

- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login and get tokens
- `POST /auth/refresh` - Refresh access token

### Children

- `GET /children` - Get all children (with pagination and filters)
- `GET /children/{id}` - Get a single child
- `POST /children` - Create a new child
- `PUT /children/{id}` - Update a child
- `DELETE /children/{id}` - Delete a child
- `GET /children/{id}/logs` - Get logs for a child
- `POST /children/{id}/logs` - Create a log for a child
- `POST /children/import_csv` - Import children from CSV

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_children.py
```

## Development

### Creating a New Migration

```bash
# After modifying models
alembic revision --autogenerate -m "Description of changes"
alembic upgrade head
```

### Code Style

The project follows PEP 8 style guidelines. Consider using:
- `black` for code formatting
- `flake8` or `ruff` for linting
- `mypy` for type checking

## Features Implemented

✅ **Authentication**
- JWT-based authentication
- User registration and login
- Role-based access control (admin/staff)
- Token refresh

✅ **Children Module**
- Full CRUD operations
- Child logs/events
- CSV import with validation
- Search and filtering

✅ **Utilities**
- Hebrew date conversion
- CSV import with duplicate detection

## TODO

- [ ] Yearly events module
- [ ] Monthly events module
- [ ] Weekly plans module
- [ ] Daily logs module
- [ ] Parent meetings module
- [ ] Payments module (incoming and outgoing)
- [ ] Settings module
- [ ] File upload for logo
- [ ] Additional unit tests

## License

Proprietary - All rights reserved

