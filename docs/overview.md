# Project Overview

## Introduction

**Car API** is a modern RESTful API built with FastAPI for managing vehicles, brands, and users. The project provides a complete solution for vehicle registration, brand management, and user authentication with JWT tokens.

## Objectives

- Provide a scalable and secure API for vehicle management
- Implement best practices for REST API development
- Support CRUD operations for cars, brands, and users
- Ensure data integrity through validation and relationships
- Enable secure authentication and authorization

## Key Features

| Feature | Description |
|---------|-------------|
| **User Management** | Complete CRUD operations for user registration and management |
| **Vehicle Management** | Register, update, and manage vehicles with detailed specifications |
| **Brand Management** | Manage vehicle brands with active/inactive status |
| **JWT Authentication** | Secure token-based authentication with refresh capability |
| **Ownership Control** | Users can only manage their own vehicles |
| **Advanced Filtering** | Search and filter vehicles by multiple criteria |
| **Pagination** | Efficient data retrieval with offset/limit pagination |

## Architecture

The project follows a layered architecture pattern:

```
┌─────────────────────────────────────────────────┐
│                 Client Layer                     │
│              (HTTP Requests)                     │
└─────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────┐
│                 Router Layer                     │
│           (Endpoint Definitions)                 │
└─────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────┐
│               Business Logic                     │
│         (Security & Validation)                  │
└─────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────┐
│               Data Access Layer                  │
│            (SQLAlchemy ORM)                      │
└─────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────┐
│                 Database                         │
│            (SQLite/PostgreSQL)                   │
└─────────────────────────────────────────────────┘
```

## Main Entities

### User
Represents system users who can register and manage vehicles.

### Car
Represents vehicles with detailed specifications including model, year, color, fuel type, transmission, and pricing.

### Brand
Represents vehicle manufacturers/brands (e.g., Toyota, Honda, Ford).

## API Versioning

The API uses URL-based versioning. Current version: **v1**

```
/api/v1/auth
/api/v1/users
/api/v1/brands
/api/v1/cars
```

## Health Check

A health check endpoint is available to verify API status:

```
GET /health_check
```

Response:
```json
{
  "status": "ok"
}
```

## License

This project is proprietary software. All rights reserved.
