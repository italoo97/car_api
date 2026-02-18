import pytest
from httpx import AsyncClient


class TestTokenEndpoint:
    """Tests for token authentication endpoint."""

    @pytest.mark.asyncio
    async def test_get_token_success(self, client: AsyncClient, test_user):
        """Test successful token generation."""
        response = await client.post(
            '/api/v1/auth/token',
            json={'email': 'test@example.com', 'password': 'password123'},
        )

        assert response.status_code == 200
        data = response.json()
        assert 'access_token' in data
        assert data['token_type'] == 'bearer'
        assert len(data['access_token']) > 0

    @pytest.mark.asyncio
    async def test_get_token_invalid_email(self, client: AsyncClient):
        """Test token generation with invalid email."""
        response = await client.post(
            '/api/v1/auth/token',
            json={'email': 'nonexistent@example.com', 'password': 'password123'},
        )

        assert response.status_code == 401
        assert 'Invalid email or password' in response.json()['detail']

    @pytest.mark.asyncio
    async def test_get_token_invalid_password(self, client: AsyncClient, test_user):
        """Test token generation with invalid password."""
        response = await client.post(
            '/api/v1/auth/token',
            json={'email': 'test@example.com', 'password': 'wrongpassword'},
        )

        assert response.status_code == 401
        assert 'Invalid email or password' in response.json()['detail']

    @pytest.mark.asyncio
    async def test_get_token_missing_email(self, client: AsyncClient):
        """Test token generation with missing email."""
        response = await client.post(
            '/api/v1/auth/token', json={'password': 'password123'}
        )

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_token_missing_password(self, client: AsyncClient, test_user):
        """Test token generation with missing password."""
        response = await client.post(
            '/api/v1/auth/token', json={'email': 'test@example.com'}
        )

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_token_invalid_email_format(self, client: AsyncClient):
        """Test token generation with invalid email format."""
        response = await client.post(
            '/api/v1/auth/token',
            json={'email': 'invalid-email', 'password': 'password123'},
        )

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_token_short_password(
        self, client: AsyncClient, test_user, user_create_data
    ):
        """Test token generation validation for short password."""
        response = await client.post(
            '/api/v1/auth/token',
            json={'email': 'test@example.com', 'password': '12345'},
        )

        assert response.status_code == 422


class TestRefreshTokenEndpoint:
    """Tests for token refresh endpoint."""

    @pytest.mark.asyncio
    async def test_refresh_token_success(
        self, client: AsyncClient, auth_headers, test_user
    ):
        """Test successful token refresh."""
        response = await client.post(
            '/api/v1/auth/refresh_token', headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert 'access_token' in data
        assert data['token_type'] == 'bearer'
        assert len(data['access_token']) > 0

    @pytest.mark.asyncio
    async def test_refresh_token_without_auth(self, client: AsyncClient):
        """Test token refresh without authentication."""
        response = await client.post('/api/v1/auth/refresh_token')

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_refresh_token_invalid_token(self, client: AsyncClient):
        """Test token refresh with invalid token."""
        response = await client.post(
            '/api/v1/auth/refresh_token',
            headers={'Authorization': 'Bearer invalid_token'},
        )

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_refresh_token_expired(self, client: AsyncClient):
        """Test token refresh with expired token."""
        expired_token = (
            'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.'
            'eyJzdWIiOiIxIiwiZXhwIjowfQ.expired'
        )
        response = await client.post(
            '/api/v1/auth/refresh_token',
            headers={'Authorization': f'Bearer {expired_token}'},
        )

        assert response.status_code == 401


class TestProtectedEndpoint:
    """Tests for protected endpoints requiring authentication."""

    @pytest.mark.asyncio
    async def test_protected_endpoint_with_valid_token(
        self, client: AsyncClient, auth_headers
    ):
        """Test accessing protected endpoint with valid token."""
        response = await client.get('/api/v1/users/', headers=auth_headers)

        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_protected_endpoint_without_token(self, client: AsyncClient):
        """Test accessing protected endpoint without token."""
        response = await client.get('/api/v1/users/')

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_protected_endpoint_with_invalid_token(self, client: AsyncClient):
        """Test accessing protected endpoint with invalid token."""
        response = await client.get(
            '/api/v1/users/', headers={'Authorization': 'Bearer invalid_token'}
        )

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_protected_endpoint_with_malformed_token(self, client: AsyncClient):
        """Test accessing protected endpoint with malformed token."""
        response = await client.get(
            '/api/v1/users/', headers={'Authorization': 'Bearer'}
        )

        assert response.status_code == 401


class TestAuthenticationFlow:
    """Integration tests for complete authentication flow."""

    @pytest.mark.asyncio
    async def test_full_auth_flow(self, client: AsyncClient, user_create_data):
        """Test complete authentication flow: register, login, access, refresh."""
        response = await client.post('/api/v1/users/', json=user_create_data)
        assert response.status_code == 201

        response = await client.post(
            '/api/v1/auth/token',
            json={'email': user_create_data['email'], 'password': user_create_data['password']},
        )
        assert response.status_code == 200
        token = response.json()['access_token']

        headers = {'Authorization': f'Bearer {token}'}
        response = await client.get('/api/v1/users/', headers=headers)
        assert response.status_code == 200

        response = await client.post('/api/v1/auth/refresh_token', headers=headers)
        assert response.status_code == 200
        new_token = response.json()['access_token']

        new_headers = {'Authorization': f'Bearer {new_token}'}
        response = await client.get('/api/v1/users/', headers=new_headers)
        assert response.status_code == 200
