import pytest
from httpx import AsyncClient


class TestCreateBrand:
    """Tests for brand creation endpoint."""

    @pytest.mark.asyncio
    async def test_create_brand_success(
        self, client: AsyncClient, auth_headers, brand_create_data
    ):
        """Test successful brand creation."""
        response = await client.post('/api/v1/brands/', json=brand_create_data, headers=auth_headers)

        assert response.status_code == 201
        data = response.json()
        assert data['name'] == brand_create_data['name']
        assert data['is_active'] == brand_create_data['is_active']
        assert data['description'] == brand_create_data['description']
        assert 'id' in data
        assert 'created_at' in data

    @pytest.mark.asyncio
    async def test_create_brand_without_auth(
        self, client: AsyncClient, brand_create_data
    ):
        """Test brand creation without authentication."""
        response = await client.post('/api/v1/brands/', json=brand_create_data)

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_create_brand_duplicate_name(
        self, client: AsyncClient, auth_headers, test_brand
    ):
        """Test brand creation with duplicate name."""
        brand_data = {
            'name': test_brand.name,
            'is_active': True,
            'description': 'Duplicate brand',
        }

        response = await client.post('/api/v1/brands/', json=brand_data, headers=auth_headers)

        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_create_brand_short_name(
        self, client: AsyncClient, auth_headers
    ):
        """Test brand creation with short name."""
        brand_data = {
            'name': 'a',
            'is_active': True,
        }

        response = await client.post('/api/v1/brands/', json=brand_data, headers=auth_headers)

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_brand_minimal_data(
        self, client: AsyncClient, auth_headers, brand_create_data
    ):
        """Test brand creation with minimal data."""
        response = await client.post(
            '/api/v1/brands/',
            json={'name': 'Minimal Brand'},
            headers=auth_headers,
        )

        assert response.status_code == 201
        data = response.json()
        assert data['name'] == 'Minimal Brand'
        assert data['is_active'] == True
        assert data['description'] is None


class TestListBrands:
    """Tests for brand listing endpoint."""

    @pytest.mark.asyncio
    async def test_list_brands_success(self, client: AsyncClient, auth_headers):
        """Test successful brand listing."""
        response = await client.get('/api/v1/brands/', headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert 'brands' in data
        assert 'offset' in data
        assert 'limit' in data
        assert isinstance(data['brands'], list)

    @pytest.mark.asyncio
    async def test_list_brands_without_auth(self, client: AsyncClient):
        """Test brand listing without authentication."""
        response = await client.get('/api/v1/brands/')

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_list_brands_with_pagination(
        self, client: AsyncClient, auth_headers, test_brand, test_brand_2
    ):
        """Test brand listing with pagination."""
        response = await client.get(
            '/api/v1/brands/', params={'offset': 0, 'limit': 1}, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data['brands']) == 1
        assert data['offset'] == 0
        assert data['limit'] == 1

    @pytest.mark.asyncio
    async def test_list_brands_with_search(
        self, client: AsyncClient, auth_headers, test_brand
    ):
        """Test brand listing with search."""
        response = await client.get(
            '/api/v1/brands/', params={'search': 'toyota'}, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data['brands']) >= 1
        assert data['brands'][0]['name'].lower() == 'toyota'

    @pytest.mark.asyncio
    async def test_list_brands_filter_by_active(
        self, client: AsyncClient, auth_headers, test_brand, test_brand_2
    ):
        """Test brand listing filtered by active status."""
        response = await client.get(
            '/api/v1/brands/', params={'is_active': True}, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data['brands']) >= 2
        for brand in data['brands']:
            assert brand['is_active'] == True


class TestGetBrand:
    """Tests for getting single brand endpoint."""

    @pytest.mark.asyncio
    async def test_get_brand_success(
        self, client: AsyncClient, auth_headers, test_brand
    ):
        """Test successful brand retrieval."""
        response = await client.get(
            f'/api/v1/brands/{test_brand.id}', headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data['id'] == test_brand.id
        assert data['name'] == test_brand.name

    @pytest.mark.asyncio
    async def test_get_brand_not_found(self, client: AsyncClient, auth_headers):
        """Test getting non-existent brand."""
        response = await client.get('/api/v1/brands/99999', headers=auth_headers)

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_brand_without_auth(self, client: AsyncClient, test_brand):
        """Test getting brand without authentication."""
        response = await client.get(f'/api/v1/brands/{test_brand.id}')

        assert response.status_code == 401


class TestUpdateBrand:
    """Tests for brand update endpoint."""

    @pytest.mark.asyncio
    async def test_update_brand_success(
        self, client: AsyncClient, auth_headers, test_brand
    ):
        """Test successful brand update."""
        update_data = {'name': 'Toyota Updated'}

        response = await client.put(
            f'/api/v1/brands/{test_brand.id}', json=update_data, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data['name'] == 'Toyota Updated'
        assert data['id'] == test_brand.id

    @pytest.mark.asyncio
    async def test_update_brand_description(
        self, client: AsyncClient, auth_headers, test_brand
    ):
        """Test updating brand description."""
        update_data = {'description': 'Updated description'}

        response = await client.put(
            f'/api/v1/brands/{test_brand.id}', json=update_data, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data['description'] == 'Updated description'

    @pytest.mark.asyncio
    async def test_update_brand_not_found(self, client: AsyncClient, auth_headers):
        """Test updating non-existent brand."""
        update_data = {'name': 'Updated Brand'}

        response = await client.put(
            '/api/v1/brands/99999', json=update_data, headers=auth_headers
        )

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_brand_duplicate_name(
        self, client: AsyncClient, auth_headers, test_brand, test_brand_2
    ):
        """Test updating brand with duplicate name."""
        update_data = {'name': test_brand_2.name}

        response = await client.put(
            f'/api/v1/brands/{test_brand.id}', json=update_data, headers=auth_headers
        )

        assert response.status_code == 400


class TestDeleteBrand:
    """Tests for brand deletion endpoint."""

    @pytest.mark.asyncio
    async def test_delete_brand_success(
        self, client: AsyncClient, auth_headers, test_brand_2
    ):
        """Test successful brand deletion."""
        response = await client.delete(
            f'/api/v1/brands/{test_brand_2.id}', headers=auth_headers
        )

        assert response.status_code == 204

        response = await client.get(
            f'/api/v1/brands/{test_brand_2.id}', headers=auth_headers
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_brand_not_found(self, client: AsyncClient, auth_headers):
        """Test deleting non-existent brand."""
        response = await client.delete('/api/v1/brands/99999', headers=auth_headers)

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_brand_without_auth(self, client: AsyncClient, test_brand):
        """Test deleting brand without authentication."""
        response = await client.delete(f'/api/v1/brands/{test_brand.id}')

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_delete_brand_with_cars(
        self, client: AsyncClient, auth_headers, test_brand
    ):
        """Test deleting brand with associated cars."""
        response = await client.delete(
            f'/api/v1/brands/{test_brand.id}', headers=auth_headers
        )

        assert response.status_code == 400
