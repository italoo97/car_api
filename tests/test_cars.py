import pytest
from httpx import AsyncClient


class TestCreateCar:
    """Tests for car creation endpoint."""

    @pytest.mark.asyncio
    async def test_create_car_success(
        self, client: AsyncClient, auth_headers, test_brand, test_user
    ):
        """Test successful car creation."""
        car_data = {
            'model': 'Mustang',
            'factory_year': 2024,
            'model_year': 2024,
            'color': 'Blue',
            'plate': 'DEF9012',
            'fuel_type': 'gasoline',
            'transmission': 'automatic',
            'price': 250000.00,
            'description': 'Sports car',
            'is_available': True,
            'brand_id': test_brand.id,
            'owner_id': test_user.id,
        }
        response = await client.post('/api/v1/cars/', json=car_data)

        assert response.status_code == 201
        data = response.json()
        assert data['model'] == car_data['model']
        assert data['plate'] == car_data['plate']
        assert float(data['price']) == car_data['price']
        assert 'id' in data
        assert 'brand' in data
        assert 'owner' in data

    @pytest.mark.asyncio
    async def test_create_car_without_auth(self, client: AsyncClient, test_brand, test_user):
        """Test car creation without authentication."""
        car_data = {
            'model': 'Mustang',
            'factory_year': 2024,
            'model_year': 2024,
            'color': 'Blue',
            'plate': 'DEF9012',
            'fuel_type': 'gasoline',
            'transmission': 'automatic',
            'price': 250000.00,
            'brand_id': test_brand.id,
            'owner_id': test_user.id,
        }
        response = await client.post('/api/v1/cars/', json=car_data)

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_create_car_duplicate_plate(
        self, client: AsyncClient, auth_headers, test_car
    ):
        """Test car creation with duplicate plate."""
        car_data = {
            'model': 'Another Car',
            'factory_year': 2024,
            'model_year': 2024,
            'color': 'Red',
            'plate': test_car.plate,
            'fuel_type': 'gasoline',
            'transmission': 'automatic',
            'price': 100000.00,
            'brand_id': test_car.brand_id,
            'owner_id': test_car.owner_id,
        }

        response = await client.post('/api/v1/cars/', json=car_data)

        assert response.status_code == 400
        assert 'already registered' in response.json()['detail'].lower()

    @pytest.mark.asyncio
    async def test_create_car_invalid_brand(
        self, client: AsyncClient, auth_headers, test_user
    ):
        """Test car creation with invalid brand."""
        car_data = {
            'model': 'Mustang',
            'factory_year': 2024,
            'model_year': 2024,
            'color': 'Blue',
            'plate': 'NEW1234',
            'fuel_type': 'gasoline',
            'transmission': 'automatic',
            'price': 250000.00,
            'brand_id': 99999,
            'owner_id': test_user.id,
        }

        response = await client.post('/api/v1/cars/', json=car_data)

        assert response.status_code == 400
        assert 'brand' in response.json()['detail'].lower()

    @pytest.mark.asyncio
    async def test_create_car_invalid_owner(
        self, client: AsyncClient, auth_headers, test_brand
    ):
        """Test car creation with invalid owner."""
        car_data = {
            'model': 'Mustang',
            'factory_year': 2024,
            'model_year': 2024,
            'color': 'Blue',
            'plate': 'NEW5678',
            'fuel_type': 'gasoline',
            'transmission': 'automatic',
            'price': 250000.00,
            'brand_id': test_brand.id,
            'owner_id': 99999,
        }

        response = await client.post('/api/v1/cars/', json=car_data)

        assert response.status_code == 400
        assert 'owner' in response.json()['detail'].lower()

    @pytest.mark.asyncio
    async def test_create_car_invalid_fuel_type(
        self, client: AsyncClient, auth_headers, test_brand, test_user
    ):
        """Test car creation with invalid fuel type."""
        car_data = {
            'model': 'Mustang',
            'factory_year': 2024,
            'model_year': 2024,
            'color': 'Blue',
            'plate': 'NEW9012',
            'fuel_type': 'invalid',
            'transmission': 'automatic',
            'price': 250000.00,
            'brand_id': test_brand.id,
            'owner_id': test_user.id,
        }

        response = await client.post('/api/v1/cars/', json=car_data)

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_car_invalid_transmission(
        self, client: AsyncClient, auth_headers, test_brand, test_user
    ):
        """Test car creation with invalid transmission."""
        car_data = {
            'model': 'Mustang',
            'factory_year': 2024,
            'model_year': 2024,
            'color': 'Blue',
            'plate': 'NEW3456',
            'fuel_type': 'gasoline',
            'transmission': 'invalid',
            'price': 250000.00,
            'brand_id': test_brand.id,
            'owner_id': test_user.id,
        }

        response = await client.post('/api/v1/cars/', json=car_data)

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_car_invalid_year(
        self, client: AsyncClient, auth_headers, test_brand, test_user
    ):
        """Test car creation with invalid year."""
        car_data = {
            'model': 'Mustang',
            'factory_year': 1800,
            'model_year': 2024,
            'color': 'Blue',
            'plate': 'NEW7890',
            'fuel_type': 'gasoline',
            'transmission': 'automatic',
            'price': 250000.00,
            'brand_id': test_brand.id,
            'owner_id': test_user.id,
        }

        response = await client.post('/api/v1/cars/', json=car_data)

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_car_negative_price(
        self, client: AsyncClient, auth_headers, test_brand, test_user
    ):
        """Test car creation with negative price."""
        car_data = {
            'model': 'Mustang',
            'factory_year': 2024,
            'model_year': 2024,
            'color': 'Blue',
            'plate': 'NEW1111',
            'fuel_type': 'gasoline',
            'transmission': 'automatic',
            'price': -100,
            'brand_id': test_brand.id,
            'owner_id': test_user.id,
        }

        response = await client.post('/api/v1/cars/', json=car_data)

        assert response.status_code == 422


class TestListCars:
    """Tests for car listing endpoint."""

    @pytest.mark.asyncio
    async def test_list_cars_success(self, client: AsyncClient, auth_headers, test_car):
        """Test successful car listing."""
        response = await client.get('/api/v1/cars/', headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert 'cars' in data
        assert 'offset' in data
        assert 'limit' in data
        assert isinstance(data['cars'], list)

    @pytest.mark.asyncio
    async def test_list_cars_without_auth(self, client: AsyncClient):
        """Test car listing without authentication."""
        response = await client.get('/api/v1/cars/')

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_list_cars_with_pagination(
        self, client: AsyncClient, auth_headers, test_car, test_car_2
    ):
        """Test car listing with pagination."""
        response = await client.get(
            '/api/v1/cars/', params={'offset': 0, 'limit': 1}, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data['cars']) == 1
        assert data['offset'] == 0
        assert data['limit'] == 1

    @pytest.mark.asyncio
    async def test_list_cars_with_search(
        self, client: AsyncClient, auth_headers, test_car
    ):
        """Test car listing with search."""
        response = await client.get(
            '/api/v1/cars/', params={'search': 'corolla'}, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data['cars']) >= 1
        assert data['cars'][0]['model'].lower() == 'corolla'

    @pytest.mark.asyncio
    async def test_list_cars_filter_by_brand(
        self, client: AsyncClient, auth_headers, test_car
    ):
        """Test car listing filtered by brand."""
        response = await client.get(
            '/api/v1/cars/', params={'brand_id': test_car.brand_id}, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data['cars']) >= 1

    @pytest.mark.asyncio
    async def test_list_cars_filter_by_owner(
        self, client: AsyncClient, auth_headers, test_car
    ):
        """Test car listing filtered by owner."""
        response = await client.get(
            '/api/v1/cars/', params={'owner_id': test_car.owner_id}, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data['cars']) >= 1

    @pytest.mark.asyncio
    async def test_list_cars_filter_by_fuel_type(
        self, client: AsyncClient, auth_headers, test_car
    ):
        """Test car listing filtered by fuel type."""
        response = await client.get(
            '/api/v1/cars/', params={'fuel_type': 'hybrid'}, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data['cars']) >= 1

    @pytest.mark.asyncio
    async def test_list_cars_filter_by_price_range(
        self, client: AsyncClient, auth_headers, test_car, test_car_2
    ):
        """Test car listing filtered by price range."""
        response = await client.get(
            '/api/v1/cars/',
            params={'min_price': 100000, 'max_price': 200000},
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        for car in data['cars']:
            assert float(car['price']) >= 100000
            assert float(car['price']) <= 200000

    @pytest.mark.asyncio
    async def test_list_cars_filter_by_availability(
        self, client: AsyncClient, auth_headers, test_car
    ):
        """Test car listing filtered by availability."""
        response = await client.get(
            '/api/v1/cars/', params={'is_available': True}, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        for car in data['cars']:
            assert car['is_available'] == True


class TestGetCar:
    """Tests for getting single car endpoint."""

    @pytest.mark.asyncio
    async def test_get_car_success(
        self, client: AsyncClient, auth_headers, test_car
    ):
        """Test successful car retrieval by owner."""
        response = await client.get(
            f'/api/v1/cars/{test_car.id}', headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data['id'] == test_car.id
        assert data['model'] == test_car.model
        assert 'brand' in data
        assert 'owner' in data

    @pytest.mark.asyncio
    async def test_get_car_not_owner(
        self, client: AsyncClient, auth_headers_user_2, test_car
    ):
        """Test getting car without ownership."""
        response = await client.get(
            f'/api/v1/cars/{test_car.id}', headers=auth_headers_user_2
        )

        assert response.status_code == 403
        assert 'permission' in response.json()['detail'].lower()

    @pytest.mark.asyncio
    async def test_get_car_not_found(self, client: AsyncClient, auth_headers):
        """Test getting non-existent car."""
        response = await client.get('/api/v1/cars/99999', headers=auth_headers)

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_car_without_auth(self, client: AsyncClient, test_car):
        """Test getting car without authentication."""
        response = await client.get(f'/api/v1/cars/{test_car.id}')

        assert response.status_code == 401


class TestUpdateCar:
    """Tests for car update endpoint."""

    @pytest.mark.asyncio
    async def test_update_car_success(
        self, client: AsyncClient, auth_headers, test_car
    ):
        """Test successful car update by owner."""
        update_data = {'price': 160000.00}

        response = await client.put(
            f'/api/v1/cars/{test_car.id}', json=update_data, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert float(data['price']) == 160000.00
        assert data['id'] == test_car.id

    @pytest.mark.asyncio
    async def test_update_car_not_owner(
        self, client: AsyncClient, auth_headers_user_2, test_car
    ):
        """Test updating car without ownership."""
        update_data = {'price': 160000.00}

        response = await client.put(
            f'/api/v1/cars/{test_car.id}', json=update_data, headers=auth_headers_user_2
        )

        assert response.status_code == 403
        assert 'permission' in response.json()['detail'].lower()

    @pytest.mark.asyncio
    async def test_update_car_not_found(self, client: AsyncClient, auth_headers):
        """Test updating non-existent car."""
        update_data = {'price': 160000.00}

        response = await client.put(
            '/api/v1/cars/99999', json=update_data, headers=auth_headers
        )

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_car_plate_duplicate(
        self, client: AsyncClient, auth_headers, test_car, test_car_2
    ):
        """Test updating car with duplicate plate."""
        update_data = {'plate': test_car_2.plate}

        response = await client.put(
            f'/api/v1/cars/{test_car.id}', json=update_data, headers=auth_headers
        )

        assert response.status_code == 400
        assert 'already registered' in response.json()['detail'].lower()

    @pytest.mark.asyncio
    async def test_update_car_description(
        self, client: AsyncClient, auth_headers, test_car
    ):
        """Test updating car description."""
        update_data = {'description': 'Updated description'}

        response = await client.put(
            f'/api/v1/cars/{test_car.id}', json=update_data, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data['description'] == 'Updated description'

    @pytest.mark.asyncio
    async def test_update_car_availability(
        self, client: AsyncClient, auth_headers, test_car
    ):
        """Test updating car availability."""
        update_data = {'is_available': False}

        response = await client.put(
            f'/api/v1/cars/{test_car.id}', json=update_data, headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data['is_available'] == False


class TestDeleteCar:
    """Tests for car deletion endpoint."""

    @pytest.mark.asyncio
    async def test_delete_car_success(
        self, client: AsyncClient, auth_headers_user_2, test_car_2
    ):
        """Test successful car deletion by owner."""
        response = await client.delete(
            f'/api/v1/cars/{test_car_2.id}', headers=auth_headers_user_2
        )

        assert response.status_code == 204

        response = await client.get(
            f'/api/v1/cars/{test_car_2.id}', headers=auth_headers_user_2
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_car_not_owner(
        self, client: AsyncClient, auth_headers_user_2, test_car
    ):
        """Test deleting car without ownership."""
        response = await client.delete(
            f'/api/v1/cars/{test_car.id}', headers=auth_headers_user_2
        )

        assert response.status_code == 403
        assert 'permission' in response.json()['detail'].lower()

    @pytest.mark.asyncio
    async def test_delete_car_not_found(self, client: AsyncClient, auth_headers):
        """Test deleting non-existent car."""
        response = await client.delete('/api/v1/cars/99999', headers=auth_headers)

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_car_without_auth(self, client: AsyncClient, test_car):
        """Test deleting car without authentication."""
        response = await client.delete(f'/api/v1/cars/{test_car.id}')

        assert response.status_code == 401


class TestCarOwnership:
    """Tests for car ownership verification."""

    @pytest.mark.asyncio
    async def test_user_can_only_access_own_cars(
        self, client: AsyncClient, auth_headers, test_car, test_car_2
    ):
        """Test that user can only access their own cars."""
        response = await client.get('/api/v1/cars/', headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        for car in data['cars']:
            assert car['owner_id'] == test_car.owner_id

    @pytest.mark.asyncio
    async def test_user_cannot_update_others_car(
        self, client: AsyncClient, auth_headers, test_car_2
    ):
        """Test that user cannot update another user's car."""
        update_data = {'price': 999999.00}

        response = await client.put(
            f'/api/v1/cars/{test_car_2.id}', json=update_data, headers=auth_headers
        )

        assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_user_cannot_delete_others_car(
        self, client: AsyncClient, auth_headers, test_car_2
    ):
        """Test that user cannot delete another user's car."""
        response = await client.delete(
            f'/api/v1/cars/{test_car_2.id}', headers=auth_headers
        )

        assert response.status_code == 403
