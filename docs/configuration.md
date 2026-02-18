# Configuration

This document describes how to configure the Car API using environment variables.

## Environment Variables

Create a `.env` file in the project root directory with the following variables:

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABASE_URL` | Database connection string | `sqlite+aiosqlite:///./car_api.db` |
| `JWT_SECRET_KEY` | Secret key for JWT token signing | `your-secret-key-here` |

### Optional Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `JWT_ALGORITHM` | JWT signing algorithm | `HS256` |
| `JWT_EXPIRATION_MINUTES` | Token expiration time in minutes | `30` |

## Example .env File

```bash
# Database Configuration
DATABASE_URL=sqlite+aiosqlite:///./car_api.db

# JWT Configuration
JWT_SECRET_KEY=your-super-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=30
```

## Database Configuration

### SQLite (Development)

```bash
DATABASE_URL=sqlite+aiosqlite:///./car_api.db
```

### PostgreSQL (Production)

```bash
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/car_api
```

**Note:** For PostgreSQL, install the asyncpg driver:
```bash
poetry add asyncpg
```

## JWT Configuration

### Generating a Secure Secret Key

```bash
# Using Python
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Using OpenSSL
openssl rand -hex 32
```

### Security Recommendations

| Environment | Recommendation |
|-------------|----------------|
| **Development** | Use a random string (min 32 characters) |
| **Production** | Use a cryptographically secure key (min 64 characters) |
| **Never** | Use default keys, commit keys to version control |

## Configuration Class

The configuration is managed by the `Settings` class in `car_api/core/settings.py`:

```python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env', env_file_encoding='utf-8'
    )

    DATABASE_URL: str
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = 'HS256'
    JWT_EXPIRATION_MINUTES: int = 30
```

## Loading Configuration

The settings are automatically loaded when the application starts:

```python
from car_api.core.settings import Settings

settings = Settings()
print(settings.DATABASE_URL)
```

## Environment-Specific Configuration

### Development

```bash
# .env.development
DATABASE_URL=sqlite+aiosqlite:///./car_api_dev.db
JWT_SECRET_KEY=dev-secret-key
JWT_EXPIRATION_MINUTES=60
```

### Production

```bash
# .env.production
DATABASE_URL=postgresql+asyncpg://user:pass@db:5432/car_api
JWT_SECRET_KEY=super-secure-production-key
JWT_EXPIRATION_MINUTES=15
```

## Security Best Practices

1. **Never commit `.env` files** - Add to `.gitignore`
2. **Use environment variables in production** - Don't rely on `.env` files
3. **Rotate keys periodically** - Change JWT_SECRET_KEY regularly
4. **Use different keys per environment** - Never reuse keys
5. **Restrict file permissions** - `chmod 600 .env`

## Verification

Verify your configuration is correct:

```bash
# Start the server
poetry run task run

# Check health endpoint
curl http://localhost:8000/health_check
```

If configuration is incorrect, the application will fail to start with a clear error message.
