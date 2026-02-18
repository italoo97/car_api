import pytest
from httpx import AsyncClient


class TestCreateUser:
    """Tests for user creation endpoint."""

    @pytest.mark.asyncio
    async def test_create_user_success(self, client: AsyncClient, user_create_data):
        """Test successful user creation."""
        response = await client.post('/api/v1/users/', json=user_create_data)

        assert response.status_code == 201
        data = response.json()
        assert data['username'] == user_create_data['username']
        assert data['email'] == user_create_data['email']
        assert 'id' in data
        assert 'created_at' in data
        assert 'updated_at' in data

    @pytest.mark.asyncio
    async def test_create_user_duplicate_username(
        self, client: AsyncClient, test_user
    ):
        """Test user creation with duplicate username."""
        user_data = {
            'username': test_user.username,
            'email': 'different@example.com',
            'password': 'password123',
        }

        response = await client.post('/api/v1/users/', json=user_data)

        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_create_user_duplicate_email(
        self, client: AsyncClient, test_user
    ):
        """Test user creation with duplicate email."""
        user_data = {
            'username': 'different_user',
            'email': test_user.email,
            'password': 'password123',
        }

        response = await client.post('/api/v1/users/', json=user_data)

        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_create_user_short_username(
        self, client: AsyncClient, user_create_data
    ):
        """Test user creation with short username."""
        user_create_data['username'] = 'ab'

        response = await client.post('/api/v1/users/', json=user_create_data)

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_user_short_password(
        self, client: AsyncClient, user_create_data
    ):
        """Test user creation with short password."""
        user_create_data['password'] = '12345'

        response = await client.post('/api/v1/users/', json=user_create_data)

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_user_invalid_email(self, client: AsyncClient, user_create_data):
        """Test user creation with invalid email."""
        user_create_data['email'] = 'invalid-email'

        response = await client.post('/api/v1/users/', json=user_create_data)

        assert response.status_code == 422


class TestListUsers:
    """Tests for user listing endpoint."""

    @pytest.mark.asyncio
    async def test_list_users_success(self, client: AsyncClient, auth_headers):
        """Test successful user listing."""
        response = await client.get('/api/v1/users/', headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert 'users' in data
        assert 'offset' in data
        assert 'limit' in data
        assert isinstance(data['users'], list)

    @pytest.mark.asyncio
    async def test_list_users_without_auth(self, client: AsyncClient):
        """Test user listing without authentication."""
        response = await client.get('/api/v1/users/')

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_list_users_with_pagination(
        self, client: AsyncClient, auth_headers, test_user, test_user_2
    ):
        """Test user listing with pagination."""
        response = await client.get(
            '/api/v1/users/', params={'offset': 0, 'limit': 1}, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data['users']) == 1
        assert data['offset'] == 0
        assert data['limit'] == 1

    @pytest.mark.asyncio
    async def test_list_users_with_search(
        self, client: AsyncClient, auth_headers, test_user
    ):
        """Test user listing with search."""
        response = await client.get(
            '/api/v1/users/', params={'search': 'testuser'}, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data['users']) >= 1
        assert data['users'][0]['username'] == 'testuser'


class TestGetUser:
    """Tests for getting single user endpoint."""

    @pytest.mark.asyncio
    async def test_get_user_success(self, client: AsyncClient, auth_headers, test_user):
        """Test successful user retrieval."""
        response = await client.get(
            f'/api/v1/users/{test_user.id}', headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data['id'] == test_user.id
        assert data['username'] == test_user.username
        assert data['email'] == test_user.email

    @pytest.mark.asyncio
    async def test_get_user_not_found(self, client: AsyncClient, auth_headers):
        """Test getting non-existent user."""
        response = await client.get('/api/v1/users/99999', headers=auth_headers)

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_user_without_auth(self, client: AsyncClient, test_user):
        """Test getting user without authentication."""
        response = await client.get(f'/api/v1/users/{test_user.id}')

        assert response.status_code == 401


class TestUpdateUser:
    """Tests for user update endpoint."""

    @pytest.mark.asyncio
    async def test_update_user_success(
        self, client: AsyncClient, auth_headers, test_user
    ):
        """Test successful user update."""
        update_data = {'username': 'updated_user'}

        response = await client.put(
            f'/api/v1/users/{test_user.id}', json=update_data, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data['username'] == 'updated_user'
        assert data['id'] == test_user.id

    @pytest.mark.asyncio
    async def test_update_user_email(
        self, client: AsyncClient, auth_headers, test_user
    ):
        """Test updating user email."""
        update_data = {'email': 'newemail@example.com'}

        response = await client.put(
            f'/api/v1/users/{test_user.id}', json=update_data, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data['email'] == 'newemail@example.com'

    @pytest.mark.asyncio
    async def test_update_user_not_found(self, client: AsyncClient, auth_headers):
        """Test updating non-existent user."""
        update_data = {'username': 'updated_user'}

        response = await client.put(
            '/api/v1/users/99999', json=update_data, headers=auth_headers
        )

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_user_duplicate_username(
        self, client: AsyncClient, auth_headers, test_user, test_user_2
    ):
        """Test updating user with duplicate username."""
        update_data = {'username': test_user_2.username}

        response = await client.put(
            f'/api/v1/users/{test_user_2.id}', json=update_data, headers=auth_headers
        )

        assert response.status_code == 400


class TestDeleteUser:
    """Tests for user deletion endpoint."""

    @pytest.mark.asyncio
    async def test_delete_user_success(
        self, client: AsyncClient, auth_headers, test_user_2
    ):
        """Test successful user deletion."""
        response = await client.delete(
            f'/api/v1/users/{test_user_2.id}', headers=auth_headers
        )

        assert response.status_code == 204

        response = await client.get(
            f'/api/v1/users/{test_user_2.id}', headers=auth_headers
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_user_not_found(self, client: AsyncClient, auth_headers):
        """Test deleting non-existent user."""
        response = await client.delete('/api/v1/users/99999', headers=auth_headers)

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_user_without_auth(self, client: AsyncClient, test_user):
        """Test deleting user without authentication."""
        response = await client.delete(f'/api/v1/users/{test_user.id}')

        assert response.status_code == 401
