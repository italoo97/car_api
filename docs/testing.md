# Testing

This document describes the testing strategy and guidelines for the Car API project.

## Testing Framework

The project is set up for testing with **pytest** and **httpx** for API testing.

## Test Structure

```
tests/
├── __init__.py
├── conftest.py           # Shared fixtures and configuration
├── test_auth.py          # Authentication tests
├── test_users.py         # User endpoint tests
├── test_cars.py          # Car endpoint tests
└── test_brands.py        # Brand endpoint tests
```

## Running Tests

### Run All Tests

```bash
poetry run pytest
```

### Run Specific Test File

```bash
poetry run pytest tests/test_users.py
```

### Run Specific Test

```bash
poetry run pytest tests/test_users.py::test_create_user
```

### Run with Coverage

```bash
poetry run pytest --cov=car_api --cov-report=html
```

### Run with Verbose Output

```bash
poetry run pytest -v
```

## Test Configuration

### conftest.py

Create shared fixtures in `tests/conftest.py`:

```python
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from car_api.app import app
from car_api.models.base import Base

@pytest.fixture
async def db_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session = sessionmaker(engine, class_=AsyncSession)
    async with async_session() as session:
        yield session
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
async def client(db_session):
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
```

## Writing Tests

### Test Naming Convention

```python
def test_<function>_<scenario>_<expected_result>():
    pass

# Examples
def test_create_user_with_valid_data_returns_201()
def test_get_user_with_invalid_id_returns_404()
def test_delete_car_without_ownership_returns_403()
```

### Test Structure (AAA Pattern)

```python
async def test_create_user():
    # Arrange
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123"
    }
    
    # Act
    response = await client.post("/api/v1/users/", json=user_data)
    
    # Assert
    assert response.status_code == 201
    assert response.json()["username"] == "testuser"
    assert "id" in response.json()
```

## Test Examples

### Authentication Tests

```python
# tests/test_auth.py
import pytest

async def test_login_with_valid_credentials(client, test_user):
    # Arrange
    login_data = {
        "email": "test@example.com",
        "password": "password123"
    }
    
    # Act
    response = await client.post("/api/v1/auth/token", json=login_data)
    
    # Assert
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"

async def test_login_with_invalid_credentials(client):
    # Arrange
    login_data = {
        "email": "wrong@example.com",
        "password": "wrongpassword"
    }
    
    # Act
    response = await client.post("/api/v1/auth/token", json=login_data)
    
    # Assert
    assert response.status_code == 401
    assert "detail" in response.json()
```

### User Tests

```python
# tests/test_users.py
async def test_create_user(client):
    # Arrange
    user_data = {
        "username": "newuser",
        "email": "new@example.com",
        "password": "securepass123"
    }
    
    # Act
    response = await client.post("/api/v1/users/", json=user_data)
    
    # Assert
    assert response.status_code == 201
    assert response.json()["username"] == "newuser"
    assert response.json()["email"] == "new@example.com"

async def test_create_duplicate_username(client, test_user):
    # Arrange
    user_data = {
        "username": "existinguser",
        "email": "different@example.com",
        "password": "password123"
    }
    
    # Act
    response = await client.post("/api/v1/users/", json=user_data)
    
    # Assert
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]
```

### Car Tests

```python
# tests/test_cars.py
async def test_create_car(client, auth_headers, test_brand, test_user):
    # Arrange
    car_data = {
        "model": "Corolla",
        "factory_year": 2024,
        "model_year": 2024,
        "color": "Silver",
        "plate": "ABC1234",
        "fuel_type": "hybrid",
        "transmission": "automatic",
        "price": 150000.00,
        "brand_id": test_brand.id,
        "owner_id": test_user.id
    }
    
    # Act
    response = await client.post(
        "/api/v1/cars/",
        json=car_data,
        headers=auth_headers
    )
    
    # Assert
    assert response.status_code == 201
    assert response.json()["model"] == "Corolla"
    assert response.json()["plate"] == "ABC1234"

async def test_get_car_without_ownership(client, auth_headers, other_user_car):
    # Arrange & Act
    response = await client.get(
        f"/api/v1/cars/{other_user_car.id}",
        headers=auth_headers
    )
    
    # Assert
    assert response.status_code == 403
    assert "permission" in response.json()["detail"]
```

## Fixtures

### Common Fixtures

```python
# tests/conftest.py
import pytest
from car_api.models import User, Car, Brand

@pytest.fixture
async def test_user(db_session):
    user = User(
        username="testuser",
        email="test@example.com",
        password=get_password_hash("password123")
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    yield user

@pytest.fixture
async def test_brand(db_session):
    brand = Brand(name="Toyota", is_active=True)
    db_session.add(brand)
    await db_session.commit()
    await db_session.refresh(brand)
    yield brand

@pytest.fixture
async def auth_headers(client, test_user):
    response = await client.post("/api/v1/auth/token", json={
        "email": "test@example.com",
        "password": "password123"
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
```

## Test Categories

### Unit Tests

Test individual functions and methods:

```python
def test_password_hashing():
    password = "testpassword"
    hashed = get_password_hash(password)
    assert verify_password(password, hashed)
    assert not verify_password("wrongpassword", hashed)
```

### Integration Tests

Test API endpoints:

```python
async def test_full_car_crud(client, auth_headers, test_brand, test_user):
    # Create
    create_data = {...}
    create_response = await client.post("/api/v1/cars/", json=create_data)
    car_id = create_response.json()["id"]
    
    # Read
    get_response = await client.get(f"/api/v1/cars/{car_id}", headers=auth_headers)
    assert get_response.status_code == 200
    
    # Update
    update_data = {"price": 140000.00}
    update_response = await client.put(
        f"/api/v1/cars/{car_id}",
        json=update_data,
        headers=auth_headers
    )
    assert update_response.json()["price"] == 140000.00
    
    # Delete
    delete_response = await client.delete(
        f"/api/v1/cars/{car_id}",
        headers=auth_headers
    )
    assert delete_response.status_code == 204
```

## Best Practices

### 1. Test Isolation

Each test should be independent:

```python
@pytest.fixture
async def fresh_db():
    # Create fresh database for each test
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
```

### 2. Use Descriptive Names

```python
# Bad
def test_car():
    pass

# Good
def test_create_car_with_duplicate_plate_returns_400():
    pass
```

### 3. Test Edge Cases

```python
async def test_list_cars_with_max_price_filter():
    pass

async def test_list_cars_with_min_price_filter():
    pass

async def test_list_cars_with_both_price_filters():
    pass
```

### 4. Mock External Services

```python
from unittest.mock import AsyncMock, patch

async def test_with_mocked_service():
    with patch('car_api.core.security.create_access_token') as mock_token:
        mock_token.return_value = "mocked_token"
        # Test logic
```

## Coverage Goals

| Component | Target Coverage |
|-----------|-----------------|
| Routers | 90% |
| Models | 80% |
| Schemas | 80% |
| Core | 95% |
| Overall | 85% |

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.13'
      - run: pip install poetry
      - run: poetry install
      - run: poetry run pytest --cov=car_api
```

## Common Issues

### Async Test Errors

```python
# Use pytest-asyncio
@pytest.mark.asyncio
async def test_async_function():
    pass
```

### Database Cleanup

```python
# Always clean up after tests
@pytest.fixture
async def db_session():
    # Setup
    yield session
    # Teardown
    await session.close()
```
