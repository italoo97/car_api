# Authentication and Security

This document describes the authentication and security mechanisms implemented in the Car API.

## Overview

The Car API uses **JWT (JSON Web Tokens)** for stateless authentication. Users authenticate with credentials and receive a token that must be included in subsequent requests.

## Authentication Mechanism

### Token-Based Authentication

```mermaid
sequenceDiagram
    participant User
    participant API
    participant DB
    
    User->>API: POST /auth/token (email, password)
    API->>DB: Validate credentials
    DB-->>API: User data
    API->>API: Generate JWT token
    API-->>User: Return access token
    
    User->>API: GET /cars (Bearer token)
    API->>API: Validate token
    API-->>User: Return data
```

## JWT Configuration

### Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `JWT_ALGORITHM` | HS256 | Signing algorithm |
| `JWT_EXPIRATION_MINUTES` | 30 | Token validity period |
| `JWT_SECRET_KEY` | - | Secret signing key (required) |

### Token Structure

```json
{
  "sub": "1",
  "exp": 1708267200
}
```

| Claim | Description |
|-------|-------------|
| `sub` | Subject (user ID) |
| `exp` | Expiration timestamp |

## Password Security

### Hashing Algorithm

Passwords are hashed using **Argon2**, the recommended algorithm for password storage.

```python
from car_api.core.security import get_password_hash, verify_password

# Hash password
hashed_password = get_password_hash("plain_password")

# Verify password
is_valid = verify_password("plain_password", hashed_password)
```

### Password Requirements

| Requirement | Value |
|-------------|-------|
| Minimum length | 6 characters |
| Storage | Argon2 hash |
| Transmission | HTTPS recommended |

## Implementation Details

### Security Module

Location: `car_api/core/security.py`

#### Key Functions

```python
# Generate password hash
def get_password_hash(password: str) -> str

# Verify password against hash
def verify_password(plain_password: str, hashed_password: str) -> bool

# Create JWT access token
def create_access_token(data: Dict) -> str

# Verify and decode JWT token
def verify_token(token: str) -> Dict

# Authenticate user with credentials
async def authenticate_user(email: str, password: str, db: AsyncSession) -> Optional[User]

# Get current user from token
async def get_current_user(credentials: HTTPAuthorizationCredentials, db: AsyncSession) -> User

# Verify car ownership
def verify_car_ownership(user: User, car_owner_id: int) -> None
```

### Authentication Dependency

```python
from fastapi import Depends
from car_api.core.security import get_current_user

@router.get('/protected')
async def protected_route(current_user: User = Depends(get_current_user)):
    return {'user': current_user}
```

## Security Headers

### WWW-Authenticate

Unauthorized responses include the `WWW-Authenticate` header:

```
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer
```

## Ownership Verification

Cars can only be accessed by their owners:

```python
@router.get('/{car_id}')
async def get_car(
    car_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    car = await db.get(Car, car_id)
    
    # Verify ownership
    verify_car_ownership(current_user, car.owner_id)
    
    return car
```

### Ownership Check Flow

```mermaid
flowchart TD
    Request[Request for Car Resource] --> GetUser[Get Current User]
    GetUser --> GetCar[Get Car from Database]
    GetCar --> Compare{user.id == car.owner_id?}
    Compare -->|Yes| Allow[Allow Access]
    Compare -->|No| Deny[Return 403 Forbidden]
```

## Error Handling

### Authentication Errors

| Status | Code | Description |
|--------|------|-------------|
| 401 | `expired_signature` | Token has expired |
| 401 | `invalid_token` | Token is invalid |
| 401 | `user_not_found` | User from token not found |

### Error Response Format

```json
{
  "detail": "Token has expired",
  "headers": {
    "WWW-Authenticate": "Bearer"
  }
}
```

## Security Best Practices

### Token Handling

1. **Store tokens securely** - Use httpOnly cookies or secure storage
2. **Never expose tokens** - Don't log or share tokens
3. **Refresh tokens** - Use refresh endpoint before expiration
4. **Logout** - Clear tokens on client side

### Password Management

1. **Use strong passwords** - Minimum 6 characters (enforced)
2. **Hash before storage** - Argon2 hashing
3. **Never log passwords** - Sensitive data protection
4. **Rate limiting** - Prevent brute force (recommended)

### API Security

1. **Use HTTPS** - Encrypt all traffic
2. **Validate input** - Pydantic schemas
3. **Check ownership** - Resource access control
4. **Handle errors** - Don't leak information

## Example Usage

### Login and Get Token

```bash
curl -X POST http://localhost:8000/api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123"}'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Access Protected Endpoint

```bash
curl -X GET http://localhost:8000/api/v1/cars \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### Refresh Token

```bash
curl -X POST http://localhost:8000/api/v1/auth/refresh_token \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

## Security Checklist

- [ ] JWT_SECRET_KEY is strong and unique
- [ ] HTTPS is enabled in production
- [ ] Passwords are hashed with Argon2
- [ ] Token expiration is configured
- [ ] Ownership checks are in place
- [ ] Error messages don't leak data
- [ ] Input validation is enforced
- [ ] Rate limiting is considered
