# Development

This guide provides instructions for developing and working with the Car API codebase.

## Development Environment Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd car_api
```

### 2. Install Dependencies

```bash
poetry install
```

### 3. Configure Environment

Create `.env` file:

```bash
cp .env.example .env
```

Edit with your settings (see [Configuration](configuration.md)).

### 4. Initialize Database

```bash
poetry run alembic upgrade head
```

### 5. Start Development Server

```bash
poetry run task run
```

The server will start at `http://localhost:8000`.

## Available Commands

The project uses `taskipy` for task management:

| Command | Description |
|---------|-------------|
| `poetry run task run` | Start development server |
| `poetry run task lint` | Run code linter (ruff) |
| `poetry run task pre_format` | Fix linting issues |
| `poetry run task format` | Format code |
| `poetry run task docs` | Start documentation server |

## Code Quality

### Linting

```bash
# Check code
poetry run task lint

# Auto-fix issues
poetry run task pre_format

# Format code
poetry run task format
```

### Type Checking

The project uses type hints throughout. Ensure all functions have proper type annotations:

```python
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

async def get_user(
    user_id: int,
    db: AsyncSession,
) -> Optional[User]:
    pass
```

## Database Migrations

### Create a Migration

```bash
# Auto-generate from models
poetry run alembic revision --autogenerate -m "description"

# Create empty migration
poetry run alembic revision -m "description"
```

### Apply Migrations

```bash
# Apply all pending migrations
poetry run alembic upgrade head

# Apply specific revision
poetry run alembic upgrade <revision_id>
```

### Rollback Migrations

```bash
# Rollback one migration
poetry run alembic downgrade -1

# Rollback to specific revision
poetry run alembic downgrade <revision_id>
```

### Check Migration Status

```bash
# Show current revision
poetry run alembic current

# Show pending migrations
poetry run alembic history
```

## Adding New Features

### New Model

1. Create model in `car_api/models/`
2. Export in `car_api/models/__init__.py`
3. Create migration
4. Create schema in `car_api/schemas/`
5. Create router in `car_api/routers/`
6. Register router in `car_api/app.py`

### New Endpoint

1. Add route to appropriate router
2. Include summary and status codes
3. Add type hints and docstrings
4. Test the endpoint

### Example: Adding a New Model

```python
# car_api/models/example.py
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column
from car_api.models.base import Base

class Example(Base):
    __tablename__ = 'examples'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
```

```python
# car_api/schemas/example.py
from pydantic import BaseModel, ConfigDict

class ExampleSchema(BaseModel):
    name: str

class ExamplePublicSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
```

```python
# car_api/routers/example.py
from fastapi import APIRouter, Depends, status
from car_api.core.database import get_session

router = APIRouter()

@router.post('/', status_code=status.HTTP_201_CREATED)
async def create_example(data: ExampleSchema, db=Depends(get_session)):
    pass
```

## Debugging

### Enable Debug Mode

```python
# In app.py
app = FastAPI(debug=True)
```

### Logging

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug("Debug message")
logger.info("Info message")
logger.error("Error message")
```

### Database Debugging

```python
# Enable SQL echo
from sqlalchemy import create_engine
engine = create_engine(DATABASE_URL, echo=True)
```

## API Documentation

FastAPI provides automatic documentation:

| Endpoint | URL |
|----------|-----|
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| OpenAPI JSON | http://localhost:8000/openapi.json |

## Hot Reload

The development server auto-reloads on code changes:

```bash
poetry run task run
```

## Working with Async Code

### Best Practices

```python
# Use async/await consistently
async def get_data():
    result = await db.execute(query)
    return result.scalar()

# Use async context managers
async with AsyncSession(engine) as session:
    async with session.begin():
        # transaction
        pass

# Avoid blocking calls in async functions
# Use aiohttp instead of requests
# Use aiosqlite instead of sqlite3
```

## Git Workflow

### Branch Naming

```
feature/<description>
fix/<description>
hotfix/<description>
```

### Commit Messages

Follow conventional commits:

```
feat: add new car filtering option
fix: resolve pagination bug in users endpoint
docs: update installation instructions
refactor: simplify authentication logic
test: add tests for car ownership
chore: update dependencies
```

### Pre-commit Checklist

- [ ] Code is formatted (`poetry run task format`)
- [ ] Linting passes (`poetry run task lint`)
- [ ] Tests pass
- [ ] Type hints are present
- [ ] Docstrings are complete

## Common Issues

### Import Errors

```bash
# Ensure you're in the project directory
cd car_api

# Run with poetry
poetry run python -m car_api.app
```

### Database Locked

```bash
# Remove SQLite file (development only)
rm car_api.db

# Re-run migrations
poetry run alembic upgrade head
```

### Dependency Conflicts

```bash
# Clear cache and reinstall
poetry cache clear pypi --all
poetry install --no-cache
```

## Performance Tips

1. **Use eager loading** for relationships:
```python
select(Car).options(selectinload(Car.brand))
```

2. **Add indexes** for frequently queried columns:
```python
plate: Mapped[str] = mapped_column(String(20), unique=True, index=True)
```

3. **Use pagination** for list endpoints:
```python
query = query.offset(offset).limit(limit)
```

4. **Use async operations** for I/O:
```python
await db.execute(query)
await db.commit()
```
