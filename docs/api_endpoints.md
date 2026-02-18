# API Endpoints

Complete documentation of all API endpoints in the Car API.

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

Most endpoints require authentication using JWT Bearer tokens:

```
Authorization: Bearer <your-token>
```

---

## Health Check

### GET /health_check

Check API health status.

**Authentication:** Not required

**Response:**
```json
{
  "status": "ok"
}
```

---

## Authentication Endpoints

### POST /auth/token

Obtain access token.

**Authentication:** Not required

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

**Response (401):**
```json
{
  "detail": "Invalid email or password"
}
```

### POST /auth/refresh_token

Refresh access token.

**Authentication:** Required

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

---

## User Endpoints

### POST /users/

Create a new user.

**Authentication:** Not required

**Request Body:**
```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "securepass123"
}
```

**Validation Rules:**
- `username`: Minimum 3 characters, must be unique
- `email`: Valid email format, must be unique
- `password`: Minimum 6 characters

**Response (201):**
```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "created_at": "2025-02-18T10:00:00",
  "updated_at": "2025-02-18T10:00:00"
}
```

**Response (400):**
```json
{
  "detail": "Username already registered"
}
```

### GET /users/

List all users with pagination.

**Authentication:** Required

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `offset` | int | 0 | Number of items to skip |
| `limit` | int | 100 | Maximum items to return (1-100) |
| `search` | string | null | Search in username/email |

**Response (200):**
```json
{
  "users": [
    {
      "id": 1,
      "username": "johndoe",
      "email": "john@example.com",
      "created_at": "2025-02-18T10:00:00",
      "updated_at": "2025-02-18T10:00:00"
    }
  ],
  "offset": 0,
  "limit": 100
}
```

### GET /users/{user_id}

Get user details by ID.

**Authentication:** Required

**Path Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `user_id` | int | User ID |

**Response (200):**
```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "created_at": "2025-02-18T10:00:00",
  "updated_at": "2025-02-18T10:00:00"
}
```

**Response (404):**
```json
{
  "detail": "User not found"
}
```

### PUT /users/{user_id}

Update user information.

**Authentication:** Required

**Request Body (all fields optional):**
```json
{
  "username": "newusername",
  "email": "newemail@example.com",
  "password": "newpassword123"
}
```

**Response (200):**
```json
{
  "id": 1,
  "username": "newusername",
  "email": "newemail@example.com",
  "created_at": "2025-02-18T10:00:00",
  "updated_at": "2025-02-18T11:00:00"
}
```

### DELETE /users/{user_id}

Delete a user.

**Authentication:** Required

**Response (204):** No content

**Response (404):**
```json
{
  "detail": "User not found"
}
```

---

## Brand Endpoints

### POST /brands/

Create a new brand.

**Authentication:** Required

**Request Body:**
```json
{
  "name": "Toyota",
  "is_active": true,
  "description": "Japanese automotive manufacturer"
}
```

**Validation Rules:**
- `name`: Minimum 2 characters, must be unique

**Response (201):**
```json
{
  "id": 1,
  "name": "Toyota",
  "is_active": true,
  "description": "Japanese automotive manufacturer",
  "created_at": "2025-02-18T10:00:00",
  "updated_at": "2025-02-18T10:00:00"
}
```

### GET /brands/

List all brands with pagination.

**Authentication:** Required

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `offset` | int | 0 | Number of items to skip |
| `limit` | int | 100 | Maximum items to return (1-100) |
| `search` | string | null | Search in brand name |
| `is_active` | boolean | null | Filter by active status |

**Response (200):**
```json
{
  "brands": [
    {
      "id": 1,
      "name": "Toyota",
      "is_active": true,
      "description": "Japanese automotive manufacturer",
      "created_at": "2025-02-18T10:00:00",
      "updated_at": "2025-02-18T10:00:00"
    }
  ],
  "offset": 0,
  "limit": 100
}
```

### GET /brands/{brand_id}

Get brand details by ID.

**Authentication:** Required

**Response (200):**
```json
{
  "id": 1,
  "name": "Toyota",
  "is_active": true,
  "description": "Japanese automotive manufacturer",
  "created_at": "2025-02-18T10:00:00",
  "updated_at": "2025-02-18T10:00:00"
}
```

### PUT /brands/{brand_id}

Update brand information.

**Authentication:** Required

**Request Body (all fields optional):**
```json
{
  "name": "Toyota Motor Corp",
  "is_active": true,
  "description": "Updated description"
}
```

**Response (200):** Updated brand object

### DELETE /brands/{brand_id}

Delete a brand.

**Authentication:** Required

**Response (204):** No content

**Response (400):**
```json
{
  "detail": "Cannot delete brand, there are cars associated with it"
}
```

---

## Car Endpoints

### POST /cars/

Create a new car.

**Authentication:** Required

**Request Body:**
```json
{
  "model": "Corolla",
  "factory_year": 2024,
  "model_year": 2024,
  "color": "Silver",
  "plate": "ABC1234",
  "fuel_type": "hybrid",
  "transmission": "automatic",
  "price": 150000.00,
  "description": "Well maintained vehicle",
  "is_available": true,
  "brand_id": 1,
  "owner_id": 1
}
```

**Validation Rules:**
- `model`: Minimum 2 characters
- `color`: Minimum 2 characters
- `plate`: 7-10 characters, unique
- `factory_year`, `model_year`: 1900-2030
- `price`: Must be greater than 0
- `fuel_type`: gasoline, diesel, ethanol, flex, electric, hybrid
- `transmission`: automatic, manual, semi-automatic, cvt

**Response (201):**
```json
{
  "id": 1,
  "model": "Corolla",
  "factory_year": 2024,
  "model_year": 2024,
  "color": "Silver",
  "plate": "ABC1234",
  "fuel_type": "hybrid",
  "transmission": "automatic",
  "price": "150000.00",
  "description": "Well maintained vehicle",
  "is_available": true,
  "brand_id": 1,
  "owner_id": 1,
  "created_at": "2025-02-18T10:00:00",
  "updated_at": "2025-02-18T10:00:00",
  "brand": {
    "id": 1,
    "name": "Toyota",
    "is_active": true
  },
  "owner": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com"
  }
}
```

### GET /cars/

List cars with filters.

**Authentication:** Required

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `offset` | int | 0 | Number of items to skip |
| `limit` | int | 100 | Maximum items to return (1-100) |
| `search` | string | null | Search in model, color, plate |
| `brand_id` | int | null | Filter by brand |
| `owner_id` | int | null | Filter by owner |
| `fuel_type` | string | null | Filter by fuel type |
| `transmission` | string | null | Filter by transmission |
| `is_available` | boolean | null | Filter by availability |
| `min_price` | float | null | Minimum price |
| `max_price` | float | null | Maximum price |

**Response (200):**
```json
{
  "cars": [...],
  "offset": 0,
  "limit": 100
}
```

### GET /cars/{car_id}

Get car details by ID.

**Authentication:** Required

**Note:** Only the car owner can access this endpoint.

**Response (200):** Car object with brand and owner details

**Response (403):**
```json
{
  "detail": "You do not have permission to access this resource"
}
```

### PUT /cars/{car_id}

Update car information.

**Authentication:** Required

**Note:** Only the car owner can update.

**Request Body (all fields optional):**
```json
{
  "model": "Corolla XE",
  "price": 145000.00,
  "is_available": false
}
```

**Response (200):** Updated car object

### DELETE /cars/{car_id}

Delete a car.

**Authentication:** Required

**Note:** Only the car owner can delete.

**Response (204):** No content

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request data"
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid token",
  "headers": {"WWW-Authenticate": "Bearer"}
}
```

### 403 Forbidden
```json
{
  "detail": "You do not have permission to access this resource"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 409 Conflict
```json
{
  "detail": "Resource already exists"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```
