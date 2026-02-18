# Guidelines and Standards

This document outlines the coding standards, conventions, and best practices for the Car API project.

## Code Style

### Linting and Formatting

The project uses **Ruff** for linting and formatting.

```bash
# Run linter
poetry run task lint

# Format code
poetry run task format
```

### Configuration

Ruff configuration in `pyproject.toml`:

```toml
[tool.ruff]
line-length = 79

[tool.ruff.lint]
select = ['I', 'F', 'E', 'W', 'PL', 'PT']
ignore = ['PLR2004', 'PLR0917', 'PLR0913', 'F403', 'F405']

[tool.ruff.format]
quote-style = 'single'
```

### Style Rules

| Rule | Description |
|------|-------------|
| **Line Length** | Maximum 79 characters |
| **Quotes** | Single quotes for strings |
| **Imports** | Sorted automatically (isort) |
| **Indentation** | 4 spaces (no tabs) |

## Naming Conventions

### Files and Directories

| Type | Convention | Example |
|------|------------|---------|
| Modules | snake_case | `user_manager.py` |
| Packages | snake_case | `car_api/` |
| Tests | test_*.py | `test_users.py` |

### Code Elements

| Element | Convention | Example |
|---------|------------|---------|
| Classes | PascalCase | `UserSchema`, `Car` |
| Functions | snake_case | `get_user()`, `create_car()` |
| Variables | snake_case | `user_id`, `car_list` |
| Constants | UPPER_SNAKE_CASE | `JWT_SECRET_KEY` |
| Private | Leading underscore | `_internal_method()` |

## Type Hints

Use type hints for all function parameters and return values:

```python
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession

async def get_user(
    user_id: int,
    db: AsyncSession,
) -> Optional[User]:
    """Fetch user by ID."""
    pass
```

## Documentation

### Docstrings

Use Google-style docstrings:

```python
def create_user(username: str, email: str) -> User:
    """
    Create a new user in the database.

    Args:
        username: The user's unique username
        email: The user's email address

    Returns:
        The created User object

    Raises:
        HTTPException: If username or email already exists
    """
    pass
```

### API Documentation

All endpoints must include:
- `summary`: Brief description
- `status_code`: Appropriate HTTP status
- `response_model`: Pydantic schema for response

```python
@router.post(
    '/',
    status_code=status.HTTP_201_CREATED,
    response_model=UserPublicSchema,
    summary='Create a new user',
)
async def create_user(user: UserSchema, db: AsyncSession):
    pass
```

## Project Structure

Follow the established project structure:

```
car_api/
├── core/          # Core functionality (settings, security, database)
├── models/        # SQLAlchemy models
├── schemas/       # Pydantic schemas
└── routers/       # API routers
```

## Error Handling

### HTTP Exceptions

Use appropriate HTTP status codes:

```python
from fastapi import HTTPException, status

# Not found
raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail='User not found',
)

# Bad request
raise HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST,
    detail='Email already registered',
)

# Unauthorized
raise HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail='Invalid credentials',
)
```

### Status Codes

| Code | Usage |
|------|-------|
| 200 | Successful GET, PUT, PATCH |
| 201 | Successful resource creation |
| 204 | Successful deletion (no content) |
| 400 | Bad request, validation error |
| 401 | Unauthorized, invalid token |
| 403 | Forbidden, insufficient permissions |
| 404 | Resource not found |
| 409 | Conflict (duplicate resource) |
| 500 | Internal server error |

## Database Conventions

### Models

```python
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime

class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
```

### Migrations

- Always create migrations for schema changes
- Test migrations on a fresh database
- Never modify existing migrations

```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head
```

## Security Guidelines

### Password Handling

```python
from car_api.core.security import get_password_hash, verify_password

# Hash password
hashed = get_password_hash(password)

# Verify password
is_valid = verify_password(password, hashed)
```

### JWT Tokens

```python
from car_api.core.security import create_access_token, verify_token

# Create token
token = create_access_token(data={'sub': str(user.id)})

# Verify token
payload = verify_token(token)
```

## Testing Guidelines

### Test Structure

```python
async def test_create_user():
    """Test user creation endpoint."""
    # Arrange
    user_data = {'username': 'test', 'email': 'test@test.com', 'password': '123456'}
    
    # Act
    response = client.post('/api/v1/users/', json=user_data)
    
    # Assert
    assert response.status_code == 201
    assert response.json()['username'] == 'test'
```

### Test Naming

```python
def test_<function>_<scenario>_<expected_result>():
    pass

# Example
def test_create_user_with_valid_data_returns_201():
    pass
```

## Git Guidelines

### Commit Messages

Follow conventional commits:

```
feat: add user authentication
fix: resolve token expiration issue
docs: update API documentation
refactor: simplify database queries
test: add integration tests for cars
chore: update dependencies
```

### Branch Naming

```
feature/<description>
fix/<description>
hotfix/<description>
```

## Code Review Checklist

- [ ] Code follows style guidelines
- [ ] Type hints are present
- [ ] Docstrings are complete
- [ ] Tests are included
- [ ] No sensitive data exposed
- [ ] Error handling is adequate
- [ ] Performance is considered
