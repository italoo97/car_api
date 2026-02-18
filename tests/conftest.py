import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from car_api.app import app
from car_api.core.database import get_session
from car_api.core.security import get_password_hash
from car_api.models import Base, Brand, Car, User


@pytest_asyncio.fixture(scope='function')
async def engine():
    """Create an in-memory SQLite database engine for testing."""
    engine = create_async_engine(
        'sqlite+aiosqlite:///:memory:',
        echo=False,
    )
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture(scope='function')
async def session(engine):
    """Create an async session with in-memory SQLite database."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope='function')
async def client(session):
    """Create an async test client with overridden database session."""

    async def get_session_override():
        yield session

    app.dependency_overrides[get_session] = get_session_override

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url='http://test'
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture(scope='function')
async def test_user(session):
    """Create a test user in the database."""
    user = User(
        username='testuser',
        email='test@example.com',
        password=get_password_hash('password123'),
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    yield user


@pytest_asyncio.fixture(scope='function')
async def test_user_2(session):
    """Create a second test user in the database."""
    user = User(
        username='testuser2',
        email='test2@example.com',
        password=get_password_hash('password456'),
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    yield user


@pytest_asyncio.fixture(scope='function')
async def auth_headers(client, test_user):
    """Get authentication headers with valid JWT token."""
    response = await client.post(
        '/api/v1/auth/token',
        json={'email': 'test@example.com', 'password': 'password123'},
    )
    token = response.json()['access_token']
    return {'Authorization': f'Bearer {token}'}


@pytest_asyncio.fixture(scope='function')
async def auth_headers_user_2(client, test_user_2):
    """Get authentication headers for second user."""
    response = await client.post(
        '/api/v1/auth/token',
        json={'email': 'test2@example.com', 'password': 'password456'},
    )
    token = response.json()['access_token']
    return {'Authorization': f'Bearer {token}'}


@pytest_asyncio.fixture(scope='function')
async def test_brand(session):
    """Create a test brand in the database."""
    brand = Brand(name='Toyota', is_active=True, description='Japanese brand')
    session.add(brand)
    await session.commit()
    await session.refresh(brand)
    yield brand


@pytest_asyncio.fixture(scope='function')
async def test_brand_2(session):
    """Create a second test brand in the database."""
    brand = Brand(name='Honda', is_active=True, description='Another Japanese brand')
    session.add(brand)
    await session.commit()
    await session.refresh(brand)
    yield brand


@pytest_asyncio.fixture(scope='function')
async def test_car(session, test_user, test_brand):
    """Create a test car in the database."""
    car = Car(
        model='Corolla',
        factory_year=2024,
        model_year=2024,
        color='Silver',
        plate='ABC1234',
        fuel_type='hybrid',
        transmission='automatic',
        price=150000.00,
        description='Well maintained vehicle',
        is_available=True,
        brand_id=test_brand.id,
        owner_id=test_user.id,
    )
    session.add(car)
    await session.commit()
    await session.refresh(car)
    yield car


@pytest_asyncio.fixture(scope='function')
async def test_car_2(session, test_user_2, test_brand):
    """Create a second test car owned by another user."""
    car = Car(
        model='Civic',
        factory_year=2023,
        model_year=2023,
        color='Black',
        plate='XYZ5678',
        fuel_type='gasoline',
        transmission='automatic',
        price=140000.00,
        description='Sport sedan',
        is_available=True,
        brand_id=test_brand.id,
        owner_id=test_user_2.id,
    )
    session.add(car)
    await session.commit()
    await session.refresh(car)
    yield car


@pytest.fixture
def user_create_data():
    """Return valid user creation data."""
    return {
        'username': 'newuser',
        'email': 'newuser@example.com',
        'password': 'password123',
    }


@pytest.fixture
def brand_create_data():
    """Return valid brand creation data."""
    return {
        'name': 'Ford',
        'is_active': True,
        'description': 'American brand',
    }


@pytest.fixture
def car_data_factory():
    """Return valid car creation data factory."""

    def _car_create_data(
        brand_id=1, owner_id=1, plate='DEF9012', model='Mustang'
    ):
        return {
            'model': model,
            'factory_year': 2024,
            'model_year': 2024,
            'color': 'Blue',
            'plate': plate,
            'fuel_type': 'gasoline',
            'transmission': 'automatic',
            'price': 250000.00,
            'description': 'Sports car',
            'is_available': True,
            'brand_id': brand_id,
            'owner_id': owner_id,
        }

    return _car_create_data
