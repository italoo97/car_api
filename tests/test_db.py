import pytest
from sqlalchemy import text

from car_api.models import User


@pytest.mark.asyncio
async def test_database_connection(session):
    """Test that database connection is working."""
    result = await session.execute(text('SELECT 1'))
    assert result.scalar() == 1


@pytest.mark.asyncio
async def test_database_tables_created(session):
    """Test that all tables are created in the database."""
    result = await session.execute(
        text(
            """
        SELECT name FROM sqlite_master
        WHERE type='table' AND name IN ('users', 'brands', 'cars')
        """
        )
    )
    tables = result.scalars().all()
    assert 'users' in tables
    assert 'brands' in tables
    assert 'cars' in tables


@pytest.mark.asyncio
async def test_user_model(session, test_user):
    """Test User model persistence."""
    result = await session.execute(
        text("SELECT username, email FROM users WHERE id = :id"),
        {'id': test_user.id},
    )
    user_data = result.fetchone()
    assert user_data is not None
    assert user_data.username == 'testuser'
    assert user_data.email == 'test@example.com'


@pytest.mark.asyncio
async def test_brand_model(session, test_brand):
    """Test Brand model persistence."""
    result = await session.execute(
        text("SELECT name, is_active FROM brands WHERE id = :id"),
        {'id': test_brand.id},
    )
    brand_data = result.fetchone()
    assert brand_data is not None
    assert brand_data.name == 'Toyota'
    assert brand_data.is_active == 1


@pytest.mark.asyncio
async def test_car_model(session, test_car):
    """Test Car model persistence."""
    result = await session.execute(
        text("SELECT model, plate, price FROM cars WHERE id = :id"),
        {'id': test_car.id},
    )
    car_data = result.fetchone()
    assert car_data is not None
    assert car_data.model == 'Corolla'
    assert car_data.plate == 'ABC1234'
    assert float(car_data.price) == 150000.00


@pytest.mark.asyncio
async def test_session_commit_and_rollback(session):
    """Test session commit and rollback functionality."""
    user = User(
        username='rollback_user',
        email='rollback@example.com',
        password='hashed_password',
    )
    session.add(user)
    await session.flush()
    assert user.id is not None

    await session.rollback()

    result = await session.execute(
        text("SELECT id FROM users WHERE username = 'rollback_user'")
    )
    assert result.fetchone() is None


@pytest.mark.asyncio
async def test_user_count_after_creation(session, test_user):
    """Test that user count increases after creation."""
    result = await session.execute(text('SELECT COUNT(*) FROM users'))
    count = result.scalar()
    assert count >= 1


@pytest.mark.asyncio
async def test_brand_count_after_creation(session, test_brand):
    """Test that brand count increases after creation."""
    result = await session.execute(text('SELECT COUNT(*) FROM brands'))
    count = result.scalar()
    assert count >= 1


@pytest.mark.asyncio
async def test_car_count_after_creation(session, test_car):
    """Test that car count increases after creation."""
    result = await session.execute(text('SELECT COUNT(*) FROM cars'))
    count = result.scalar()
    assert count >= 1
