# Car API - Documentation

Welcome to the **Car API** documentation, a RESTful API for managing vehicles, brands, and users.

---

## 📚 Table of Contents

| Section | Description |
|---------|-------------|
| [Overview](overview.md) | Project introduction and objectives |
| [Prerequisites](prerequisites.md) | Requirements for running the project |
| [Installation](installation.md) | Step-by-step installation guide |
| [Configuration](configuration.md) | Environment variables configuration |
| [Guidelines](guidelines.md) | Project standards and conventions |
| [Project Structure](project_structure.md) | Directories and files organization |
| [API Endpoints](api_endpoints.md) | Complete API documentation |
| [System Modeling](system_modeling.md) | System diagrams and modeling |
| [Authentication & Security](authentication_security.md) | JWT security and authentication |
| [Development](development.md) | Development guide |
| [Testing](testing.md) | Running and creating tests |
| [Deploy](deploy.md) | Deployment instructions |
| [Contributing](contributing.md) | How to contribute to the project |
| [Release Notes](release_notes.md) | Version history |

---

## 🚀 Quick Start

```bash
# Clone the repository
git clone <repository-url>
cd car_api

# Install dependencies
poetry install

# Configure environment variables
cp .env.example .env

# Run migrations
alembic upgrade head

# Start development server
poetry run task run
```

The API will be available at `http://localhost:8000`.

---

## 📖 Technologies Used

| Technology | Version | Description |
|------------|---------|-------------|
| Python | >=3.13 | Programming language |
| FastAPI | 0.128.x | Web framework |
| SQLAlchemy | 2.0.x | Database ORM |
| Pydantic | 2.12.x | Data validation |
| Alembic | 1.18.x | Database migrations |
| JWT (PyJWT) | 2.11.x | Authentication |
| aiosqlite | 0.22.x | Async SQLite database |

---

## 📞 Support

For questions or issues, please open an issue in the project repository.

---

**Version:** 0.1.0  
**Author:** Italo Santos  
**Email:** italohugodf39@gmail.com
