# Project Structure

This document describes the organization of directories and files in the Car API project.

## Root Structure

```
car_api/
├── .gitignore              # Git ignore rules
├── .ruff_cache/            # Ruff linting cache
├── car_api/                # Main application package
├── docs/                   # Documentation files
├── migrations/             # Alembic database migrations
├── tests/                  # Test files
├── poetry.lock             # Poetry dependency lock file
├── pyproject.toml          # Project configuration and dependencies
├── mkdocs.yml              # MkDocs configuration
└── README.md               # Project readme
```

## Application Package (`car_api/`)

```
car_api/
├── __init__.py             # Package initialization
├── app.py                  # FastAPI application entry point
├── core/                   # Core functionality
├── models/                 # SQLAlchemy database models
├── routers/                # API route handlers
└── schemas/                # Pydantic data schemas
```

### Core Module (`car_api/core/`)

```
car_api/core/
├── __init__.py             # Package initialization
├── database.py             # Database connection and session
├── security.py             # Authentication and security utilities
└── settings.py             # Application settings and configuration
```

| File | Description |
|------|-------------|
| `database.py` | Async database engine and session factory |
| `security.py` | Password hashing, JWT token handling, authentication |
| `settings.py` | Environment variables and configuration management |

### Models Module (`car_api/models/`)

```
car_api/models/
├── __init__.py             # Package initialization and exports
├── base.py                 # SQLAlchemy declarative base
├── users.py                # User model definition
└── cars.py                 # Car and Brand model definitions
```

| File | Description |
|------|-------------|
| `base.py` | SQLAlchemy `DeclarativeBase` class |
| `users.py` | `User` model for authentication |
| `cars.py` | `Car` and `Brand` models for vehicle management |

### Schemas Module (`car_api/schemas/`)

```
car_api/schemas/
├── __init__.py             # Package initialization
├── auth.py                 # Authentication schemas (login, token)
├── users.py                # User schemas (create, update, response)
├── cars.py                 # Car schemas (create, update, response)
└── brands.py               # Brand schemas (create, update, response)
```

| Schema | Purpose |
|--------|---------|
| `auth.py` | `TokenSchema`, `LoginRequest` |
| `users.py` | `UserSchema`, `UserPublicSchema`, `UserUpdateSchema` |
| `cars.py` | `CarSchema`, `CarPublicSchema`, `CarUpdateSchema` |
| `brands.py` | `BrandSchema`, `BrandPublicSchema`, `BrandUpdateSchema` |

### Routers Module (`car_api/routers/`)

```
car_api/routers/
├── auth.py                 # Authentication endpoints
├── users.py                # User CRUD endpoints
├── cars.py                 # Car CRUD endpoints
└── brands.py               # Brand CRUD endpoints
```

| Router | Endpoints |
|--------|-----------|
| `auth.py` | `/token`, `/refresh_token` |
| `users.py` | `POST /`, `GET /`, `GET /{id}`, `PUT /{id}`, `DELETE /{id}` |
| `cars.py` | `POST /`, `GET /`, `GET /{id}`, `PUT /{id}`, `DELETE /{id}` |
| `brands.py` | `POST /`, `GET /`, `GET /{id}`, `PUT /{id}`, `DELETE /{id}` |

## Migrations Directory (`migrations/`)

```
migrations/
├── README                  # Alembic readme
├── env.py                  # Alembic environment configuration
├── script.py.mako          # Migration template
└── versions/               # Migration files
    └── <version_id>_<description>.py
```

## Documentation Directory (`docs/`)

```
docs/
├── index.md                # Documentation home
├── overview.md             # Project overview
├── prerequisites.md        # Prerequisites
├── installation.md         # Installation guide
├── configuration.md        # Configuration guide
├── guidelines.md           # Coding guidelines
├── project_structure.md    # This file
├── api_endpoints.md        # API documentation
├── system_modeling.md      # System diagrams
├── authentication_security.md  # Security documentation
├── development.md          # Development guide
├── testing.md              # Testing guide
├── deploy.md               # Deployment guide
├── contributing.md         # Contribution guide
└── release_notes.md        # Release notes
```

## Tests Directory (`tests/`)

```
tests/
├── __init__.py             # Package initialization
├── test_auth.py            # Authentication tests
├── test_users.py           # User tests
├── test_cars.py            # Car tests
└── test_brands.py          # Brand tests
```

## Key Files

### `pyproject.toml`

Project configuration including:
- Dependencies
- Build system
- Ruff configuration
- Taskipy tasks

### `mkdocs.yml`

MkDocs documentation configuration:
- Site name
- Navigation
- Theme settings
- Plugins

### `.gitignore`

Files and directories to ignore:
- Python cache (`__pycache__/`)
- Virtual environments (`.venv/`)
- Environment files (`.env`)
- IDE files (`.vscode/`)
- Build artifacts

## File Naming Conventions

| Type | Pattern | Example |
|------|---------|---------|
| Modules | `snake_case.py` | `user_manager.py` |
| Tests | `test_*.py` | `test_users.py` |
| Migrations | `<id>_<description>.py` | `001_create_users.py` |
| Documentation | `*.md` | `installation.md` |

## Import Structure

```python
# Application entry point (app.py)
from car_api.routers import auth, brands, cars, users

# Router imports
from car_api.core.database import get_session
from car_api.core.security import get_current_user
from car_api.models import User, Car
from car_api.schemas import UserSchema, CarSchema
```

## Dependency Flow

```
routers/
    ↓
schemas/    models/
    ↓       ↓
    core/
    ↓
external (database, JWT, etc.)
```
