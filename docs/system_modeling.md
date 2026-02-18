# System Modeling

This document contains diagrams and models that describe the Car API system architecture and data flow.

## Data Models (ERD)

```mermaid
erDiagram
    USER ||--o{ CAR : "owns / manages"
    BRAND ||--o{ CAR : "categorizes"
    
    USER {
        int id PK "🔑 Primary Key"
        string username UK "👤 Unique username"
        string email UK "📧 Unique email"
        string password "🔐 Hashed with Argon2"
        datetime created_at "📅 Creation timestamp"
        datetime updated_at "🔄 Last update"
    }
    
    BRAND {
        int id PK "🔑 Primary Key"
        string name UK "🏷️ Brand name"
        boolean is_active "✅ Active status"
        text description "📝 Brand description"
        datetime created_at "📅 Creation timestamp"
        datetime updated_at "🔄 Last update"
    }
    
    CAR {
        int id PK "🔑 Primary Key"
        string model "🚗 Model name"
        int factory_year "🏭 Manufacturing year"
        int model_year "📆 Model year"
        string color "🎨 Vehicle color"
        string plate UK "🔖 License plate"
        enum fuel_type "⛽ Fuel type"
        enum transmission "⚙️ Transmission"
        decimal price "💰 Sale price"
        text description "📄 Vehicle description"
        boolean is_available "✅ Availability"
        int brand_id FK "🔗 → Brand.id"
        int owner_id FK "🔗 → User.id"
        datetime created_at "📅 Creation timestamp"
        datetime updated_at "🔄 Last update"
    }
```

### Entity Relationship Details

| Relationship | Type | Description |
|--------------|------|-------------|
| USER → CAR | One-to-Many | A user can own multiple cars |
| BRAND → CAR | One-to-Many | A brand can have multiple cars |

### Enumerations

```mermaid
classDiagram
    class FuelType {
        <<enumeration>>
        GASOLINE
        DIESEL
        ETANOL
        FLEX
        ELECTRIC
        HYBRID
    }
    
    class TransmissionType {
        <<enumeration>>
        AUTOMATIC
        MANUAL
        SEMI_AUTOMATIC
        CVT
    }
```

---

## System Architecture

```mermaid
flowchart TB
    subgraph Client["🖥️ Client Layer"]
        Browser["🌐 Web Browser"]
        Mobile["📱 Mobile App"]
        Postman["🔧 API Client"]
    end
    
    subgraph API["🚀 Car API Layer"]
        direction TB
        
        subgraph Routers["📡 Routers"]
            AuthRouter["🔐 Auth Router"]
            UserRouter["👤 User Router"]
            BrandRouter["🏷️ Brand Router"]
            CarRouter["🚗 Car Router"]
        end
        
        subgraph Core["⚙️ Core Module"]
            Security["🛡️ Security Module"]
            Database["💾 Database Module"]
            Settings["📋 Settings Module"]
        end
        
        subgraph Models["🗄️ Models"]
            UserModel["👤 User Model"]
            CarModel["🚗 Car Model"]
            BrandModel["🏷️ Brand Model"]
        end
        
        subgraph Schemas["📄 Schemas"]
            AuthSchema["🔐 Auth Schema"]
            UserSchema["👤 User Schema"]
            CarSchema["🚗 Car Schema"]
            BrandSchema["🏷️ Brand Schema"]
        end
    end
    
    subgraph Data["💿 Data Layer"]
        SQLite[("🗄️ SQLite/PostgreSQL")]
        Migrations["📜 Alembic Migrations"]
    end
    
    Client ==>|HTTPS/JSON| API
    Routers --> Core
    Routers --> Models
    Routers --> Schemas
    Core --> Data
    Models --> Data
    
    style Client fill:#e1f5ff
    style API fill:#fff4e1
    style Data fill:#e8f5e9
    style Routers fill:#f3e5f5
    style Core fill:#fff3e0
    style Models fill:#e3f2fd
    style Schemas fill:#fce4ec
```

### Layer Descriptions

| Layer | Components | Responsibility |
|-------|------------|----------------|
| **🖥️ Client** | Browser, Mobile, API Client | Consumer of the API |
| **📡 Routers** | Auth, User, Brand, Car | HTTP endpoint handlers |
| **⚙️ Core** | Security, Database, Settings | Cross-cutting concerns |
| **🗄️ Models** | User, Car, Brand | Database ORM models |
| **📄 Schemas** | Pydantic schemas | Request/Response validation |
| **💿 Data** | SQLite/PostgreSQL | Persistent storage |

---

## Authentication Flow

```mermaid
sequenceDiagram
    autonumber
    participant Client as "🖥️ Client"
    participant API as "🔐 API"
    participant DB as "💾 Database"
    participant JWT as "🎫 JWT Module"
    
    rect rgb(232, 245, 233)
        note over Client,JWT: 🔑 Login & Token Generation
        Client->>API: POST /auth/token<br/>(email, password)
        API->>DB: Query user by email
        DB-->>API: User record
        alt User not found
            API-->>Client: ❌ 401 Unauthorized
        else User found
            API->>API: Verify password hash
            alt Invalid password
                API-->>Client: ❌ 401 Unauthorized
            else Valid password
                API->>JWT: Create access token
                JWT-->>API: JWT token
                API-->>Client: ✅ 200 OK + token
            end
        end
    end
    
    rect rgb(255, 249, 224)
        note over Client,JWT: 🔒 Protected Request
        Client->>API: GET /cars<br/>Authorization: Bearer token
        API->>JWT: Verify token
        JWT-->>API: Payload (user.id)
        alt Token invalid/expired
            API-->>Client: ❌ 401 Unauthorized
        else Token valid
            API->>DB: Get current user
            DB-->>API: User object
            API->>API: Process request
            API-->>Client: ✅ 200 OK + data
        end
    end
    
    rect rgb(236, 240, 248)
        note over Client,JWT: 🔄 Token Refresh
        Client->>API: POST /auth/refresh_token
        API->>JWT: Verify current token
        JWT-->>API: Valid payload
        API->>JWT: Create new token
        JWT-->>API: New JWT token
        API-->>Client: ✅ 200 OK + new token
    end
```

### Authentication Steps

| Step | Action | Description |
|------|--------|-------------|
| 1-4 | 🔐 **Login** | Client sends credentials to `/auth/token` |
| 5-8 | ✅ **Validation** | API validates credentials against database |
| 9-10 | 🎫 **Token Generation** | JWT token created with user ID as subject |
| 11-18 | 🔒 **Token Usage** | Client includes token in Authorization header |
| 19-24 | ✅ **Token Verification** | API validates token on each request |
| 26-31 | 🔄 **Token Refresh** | Client can refresh token before expiration |

---

## Car CRUD Flow

```mermaid
flowchart TD
    Start([🚀 Start]) --> Auth{🔐 Authenticated?}
    Auth -->|❌ No| Return401[❌ Return 401]
    Auth -->|✅ Yes| Operation{⚙️ Operation?}
    
    Operation -->|➕ CREATE| Create[📝 POST /cars]
    Operation -->|📖 READ ALL| ReadAll[📋 GET /cars]
    Operation -->|📖 READ ONE| ReadOne[🔍 GET /cars/{id}]
    Operation -->|✏️ UPDATE| Update[🔄 PUT /cars/{id}]
    Operation -->|🗑️ DELETE| Delete[❌ DELETE /cars/{id}]
    
    %% CREATE Flow
    Create --> ValidateData[✅ Validate Data]
    ValidateData --> CheckPlate{🔖 Plate Exists?}
    CheckPlate -->|✅ Yes| Return400Plate[❌ 400 Duplicate Plate]
    CheckPlate -->|❌ No| CheckBrand{🏷️ Brand Exists?}
    CheckBrand -->|❌ No| Return400Brand[❌ 400 Invalid Brand]
    CheckBrand -->|✅ Yes| CheckOwner{👤 Owner Exists?}
    CheckOwner -->|❌ No| Return400Owner[❌ 400 Invalid Owner]
    CheckOwner -->|✅ Yes| SaveCar[💾 Save to DB]
    SaveCar --> Return201[✅ 201 Created]
    
    %% READ ALL Flow
    ReadAll --> ApplyFilters[🔍 Apply Filters]
    ApplyFilters --> Paginate[📄 Paginate Results]
    Paginate --> ReturnCars[📋 Return Cars List]
    
    %% READ ONE Flow
    ReadOne --> CheckOwnership{🔐 Is Owner?}
    CheckOwnership -->|❌ No| Return403[❌ 403 Forbidden]
    CheckOwnership -->|✅ Yes| GetCar[🔍 Get Car from DB]
    GetCar --> ReturnCar[📄 Return Car]
    
    %% UPDATE Flow
    Update --> CheckOwnershipUpd{🔐 Is Owner?}
    CheckOwnershipUpd -->|❌ No| Return403Upd[❌ 403 Forbidden]
    CheckOwnershipUpd -->|✅ Yes| ValidateUpdate[✅ Validate Update]
    ValidateUpdate --> SaveUpdate[💾 Save to DB]
    SaveUpdate --> ReturnUpdated[📄 Return Updated Car]
    
    %% DELETE Flow
    Delete --> CheckOwnershipDel{🔐 Is Owner?}
    CheckOwnershipDel -->|❌ No| Return403Del[❌ 403 Forbidden]
    CheckOwnershipDel -->|✅ Yes| DeleteCar[🗑️ Delete from DB]
    DeleteCar --> Return204[✅ 204 No Content]
    
    %% Styling
    style Start fill:#4caf50,color:#fff
    style Return401 fill:#f44336,color:#fff
    style Return400Plate fill:#ff9800,color:#fff
    style Return400Brand fill:#ff9800,color:#fff
    style Return400Owner fill:#ff9800,color:#fff
    style Return201 fill:#4caf50,color:#fff
    style ReturnCars fill:#2196f3,color:#fff
    style Return403 fill:#f44336,color:#fff
    style ReturnCar fill:#2196f3,color:#fff
    style Return403Upd fill:#f44336,color:#fff
    style ReturnUpdated fill:#4caf50,color:#fff
    style Return403Del fill:#f44336,color:#fff
    style Return204 fill:#4caf50,color:#fff
    style SaveCar fill:#4caf50,color:#fff
    style SaveUpdate fill:#4caf50,color:#fff
    style DeleteCar fill:#f44336,color:#fff
```

### CRUD Operations Summary

| Operation | Endpoint | 🔐 Auth Required | 🔒 Ownership Check | ✅ Success |
|-----------|----------|-----------------|-------------------|-----------|
| ➕ Create | `POST /cars` | Yes | No | 201 Created |
| 📖 Read All | `GET /cars` | Yes | No | 200 OK |
| 📖 Read One | `GET /cars/{id}` | Yes | Yes | 200 OK |
| ✏️ Update | `PUT /cars/{id}` | Yes | Yes | 200 OK |
| 🗑️ Delete | `DELETE /cars/{id}` | Yes | Yes | 204 No Content |

---

## Security Flow

```mermaid
flowchart TD
    Request["📥 Incoming Request"] --> IsProtected{"🔒 Protected<br/>Endpoint?"}
    
    IsProtected -->|❌ No| Allow["✅ Allow Access"]
    IsProtected -->|✅ Yes| HasToken{"🎫 Has Bearer<br/>Token?"}
    
    HasToken -->|❌ No| Return401Auth["❌ 401<br/>Unauthorized"]
    HasToken -->|✅ Yes| VerifyToken["🔐 Verify<br/>JWT Token"]
    
    VerifyToken --> TokenValid{"✅ Token<br/>Valid?"}
    TokenValid -->|❌ Expired| Return401Exp["❌ 401<br/>Token Expired"]
    TokenValid -->|❌ Invalid| Return401Inv["❌ 401<br/>Invalid Token"]
    TokenValid -->|✅ Yes| ExtractUser["👤 Extract User<br/>from Payload"]
    
    ExtractUser --> UserExists{"👤 User Exists<br/>in DB?"}
    UserExists -->|❌ No| Return401User["❌ 401<br/>User Not Found"]
    UserExists -->|✅ Yes| SetCurrentUser["🔐 Set Current<br/>User Context"]
    
    SetCurrentUser --> IsOwnership{"🔐 Ownership<br/>Required?"}
    IsOwnership -->|❌ No| Allow
    IsOwnership -->|✅ Yes| CheckOwner{"👤 Is Resource<br/>Owner?"}
    
    CheckOwner -->|✅ Yes| Allow
    CheckOwner -->|❌ No| Return403["❌ 403<br/>Forbidden"]
    
    Allow --> ProcessRequest["⚙️ Process<br/>Request"]
    ProcessRequest --> Response["📤 Return<br/>Response"]
    
    %% Styling
    style Request fill:#2196f3,color:#fff
    style IsProtected fill:#ff9800,color:#fff
    style HasToken fill:#ff9800,color:#fff
    style VerifyToken fill:#9c27b0,color:#fff
    style TokenValid fill:#9c27b0,color:#fff
    style ExtractUser fill:#9c27b0,color:#fff
    style UserExists fill:#9c27b0,color:#fff
    style SetCurrentUser fill:#4caf50,color:#fff
    style IsOwnership fill:#ff9800,color:#fff
    style CheckOwner fill:#ff9800,color:#fff
    style Allow fill:#4caf50,color:#fff
    style ProcessRequest fill:#2196f3,color:#fff
    style Response fill:#4caf50,color:#fff
    style Return401Auth fill:#f44336,color:#fff
    style Return401Exp fill:#f44336,color:#fff
    style Return401Inv fill:#f44336,color:#fff
    style Return401User fill:#f44336,color:#fff
    style Return403 fill:#f44336,color:#fff
```

### Security Layers

| Layer | 🛡️ Description | 🔧 Implementation |
|-------|----------------|-------------------|
| **🔐 Authentication** | Verify user identity | JWT token validation |
| **🔒 Authorization** | Verify user permissions | Ownership checks |
| **🔑 Password Security** | Secure password storage | Argon2 hashing |
| **🎫 Token Security** | Secure token handling | Expiration, signature |

### Password Hashing Flow

```mermaid
flowchart LR
    subgraph Registration["📝 Registration"]
        PlainPassword["🔑 Plain Password"] --> Hash["🔐 Argon2 Hash"]
        Hash --> StoredPassword["💾 Stored in Database"]
    end
    
    subgraph Login["🔐 Login"]
        LoginPassword["🔑 Login Password"] --> Verify["✅ Verify Hash"]
        StoredPassword --> Verify
        Verify --> Match{"🔐 Match?"}
        Match -->|✅ Yes| AuthSuccess["✅ Auth Success"]
        Match -->|❌ No| AuthFail["❌ Auth Failure"]
    end
    
    style PlainPassword fill:#2196f3,color:#fff
    style Hash fill:#9c27b0,color:#fff
    style StoredPassword fill:#4caf50,color:#fff
    style LoginPassword fill:#2196f3,color:#fff
    style Verify fill:#9c27b0,color:#fff
    style AuthSuccess fill:#4caf50,color:#fff
    style AuthFail fill:#f44336,color:#fff
```
