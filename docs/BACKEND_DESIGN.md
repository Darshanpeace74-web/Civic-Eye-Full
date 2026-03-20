# Backend Architecture Design

## Civic Eye - Flask Backend Documentation

---

## 1. Folder Structure

```
backend/
├── app.py                 # Main Flask application entry point
├── config.py              # Configuration settings
├── models.py              # Database models (SQLAlchemy ORM)
├── auth.py                # Authentication routes (citizen & admin)
├── complaints.py          # Complaint submission & retrieval routes
├── admin.py               # Admin management routes
├── priority_engine.py     # AI priority calculation module
├── email_service.py       # Email notification service
├── uploads/               # Uploaded files storage
└── civic_eye.db           # SQLite database (auto-created)
```

---

## 2. Database Schema (SQLite)

### 2.1 Users Table (Citizens)

```sql
CREATE TABLE users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    email           VARCHAR(120) UNIQUE NOT NULL,
    password_hash   VARCHAR(256) NOT NULL,
    full_name       VARCHAR(100) NOT NULL,
    phone           VARCHAR(20),
    gov_id_masked   VARCHAR(20),           -- Format: XXXX-XXXX-1234
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_active       BOOLEAN DEFAULT TRUE
);
```

### 2.2 Admins Table

```sql
CREATE TABLE admins (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        VARCHAR(50) UNIQUE NOT NULL,
    password_hash   VARCHAR(256) NOT NULL,
    full_name       VARCHAR(100),
    department      VARCHAR(100),
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_active       BOOLEAN DEFAULT TRUE
);
```

### 2.3 Complaints Table

```sql
CREATE TABLE complaints (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             INTEGER NOT NULL,
    
    -- Issue Details
    category            VARCHAR(50) NOT NULL,
    description         TEXT NOT NULL,
    location_type       VARCHAR(50) NOT NULL,
    address             VARCHAR(255),
    urgency             VARCHAR(20) NOT NULL,
    
    -- GPS Data
    latitude            FLOAT,
    longitude           FLOAT,
    
    -- File Upload
    file_path           VARCHAR(255),
    
    -- AI Priority Analysis
    priority_score      FLOAT,              -- 0.0 to 1.0
    priority_level      VARCHAR(20),        -- HIGH, MEDIUM, LOW
    priority_confidence FLOAT,              -- Percentage
    priority_explanation TEXT,
    
    -- Status Tracking
    status              VARCHAR(30) DEFAULT 'Submitted',
    resolution_days     INTEGER,
    admin_response      TEXT,
    
    -- Timestamps
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME,
    resolved_at         DATETIME,
    
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### 2.4 Email Logs Table

```sql
CREATE TABLE email_logs (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id    INTEGER,
    recipient_email VARCHAR(120) NOT NULL,
    email_type      VARCHAR(50),            -- status_update, submitted, resolved
    subject         VARCHAR(255),
    sent_at         DATETIME DEFAULT CURRENT_TIMESTAMP,
    status          VARCHAR(20) DEFAULT 'sent',
    
    FOREIGN KEY (complaint_id) REFERENCES complaints(id)
);
```

### Entity Relationship Diagram

```
┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│   USERS     │       │ COMPLAINTS  │       │   ADMINS    │
├─────────────┤       ├─────────────┤       ├─────────────┤
│ id (PK)     │──┐    │ id (PK)     │       │ id (PK)     │
│ email       │  │    │ user_id (FK)│←──────│ username    │
│ password    │  └───→│ category    │       │ password    │
│ full_name   │       │ description │       │ department  │
│ phone       │       │ priority_*  │       └─────────────┘
│ gov_id      │       │ status      │
└─────────────┘       │ admin_resp  │
                      └──────┬──────┘
                             │
                      ┌──────▼──────┐
                      │ EMAIL_LOGS  │
                      ├─────────────┤
                      │ id (PK)     │
                      │ complaint_id│
                      │ email_type  │
                      │ status      │
                      └─────────────┘
```

---

## 3. API Endpoints

### 3.1 Authentication APIs

#### POST `/api/auth/register`
Register a new citizen account.

**Request:**
```json
{
    "email": "citizen@example.com",
    "password": "securepass123",
    "full_name": "John Doe",
    "phone": "9876543210",
    "gov_id": "1234567890123456"
}
```

**Response (201):**
```json
{
    "message": "Registration successful",
    "token": "eyJhbGciOiJIUzI1...",
    "user": {
        "id": 1,
        "email": "citizen@example.com",
        "full_name": "John Doe",
        "gov_id_masked": "XXXX-XXXX-3456"
    }
}
```

---

#### POST `/api/auth/login`
Citizen login.

**Request:**
```json
{
    "email": "citizen@example.com",
    "password": "securepass123"
}
```

**Response (200):**
```json
{
    "message": "Login successful",
    "token": "eyJhbGciOiJIUzI1...",
    "user": {
        "id": 1,
        "email": "citizen@example.com",
        "full_name": "John Doe"
    }
}
```

---

#### POST `/api/admin/login`
Admin login.

**Request:**
```json
{
    "username": "admin",
    "password": "admin123"
}
```

**Response (200):**
```json
{
    "message": "Admin login successful",
    "token": "eyJhbGciOiJIUzI1...",
    "admin": {
        "id": 1,
        "username": "admin",
        "department": "Municipal Corporation"
    }
}
```

---

### 3.2 Complaint APIs

#### POST `/api/complaints`
Submit a new complaint (requires auth).

**Request (multipart/form-data):**
```
category: "Electricity"
description: "Exposed wire near main road"
location_type: "Near School"
address: "Main Street, Block A"
urgency: "High"
latitude: 28.6139
longitude: 77.2090
file: [image.jpg]
```

**Response (201):**
```json
{
    "message": "Complaint submitted successfully",
    "complaint": {
        "id": 1,
        "category": "Electricity",
        "status": "Submitted",
        "priority": {
            "score": 0.95,
            "level": "HIGH",
            "confidence": 95,
            "explanation": "Electricity hazard near school..."
        }
    }
}
```

---

#### GET `/api/complaints`
Get user's complaints (requires auth).

**Response (200):**
```json
{
    "complaints": [
        {
            "id": 1,
            "category": "Electricity",
            "description": "Exposed wire...",
            "status": "Reviewed",
            "priority_level": "HIGH",
            "priority_score": 0.95,
            "created_at": "2026-02-05T10:30:00Z"
        }
    ]
}
```

---

#### GET `/api/complaints/{id}`
Get complaint details with timeline.

**Response (200):**
```json
{
    "complaint": {
        "id": 1,
        "category": "Electricity",
        "description": "Exposed wire near main road",
        "location_type": "Near School",
        "address": "Main Street, Block A",
        "urgency": "High",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "priority_score": 0.95,
        "priority_level": "HIGH",
        "priority_confidence": 95,
        "status": "In Progress",
        "admin_response": "Team dispatched",
        "resolution_days": 2,
        "created_at": "2026-02-05T10:30:00Z"
    },
    "status_timeline": [
        {"status": "Submitted", "timestamp": "2026-02-05T10:30:00Z", "completed": true},
        {"status": "Reviewed", "timestamp": "2026-02-05T11:00:00Z", "completed": true},
        {"status": "In Progress", "timestamp": "2026-02-05T11:30:00Z", "completed": true},
        {"status": "Resolved", "timestamp": null, "completed": false}
    ]
}
```

---

### 3.3 Admin APIs

#### GET `/api/admin/complaints`
Get all complaints with filters.

**Query Parameters:**
- `status` - Filter by status
- `priority` - Filter by priority level
- `category` - Filter by category
- `sort` - Sort field (priority, date)
- `page`, `limit` - Pagination

**Response (200):**
```json
{
    "complaints": [...],
    "pagination": {
        "total": 50,
        "page": 1,
        "limit": 20,
        "pages": 3
    }
}
```

---

#### PUT `/api/admin/complaints/{id}`
Update complaint status.

**Request:**
```json
{
    "status": "In Progress",
    "resolution_days": 3,
    "admin_response": "Our team has been dispatched to the location."
}
```

**Response (200):**
```json
{
    "message": "Complaint updated successfully",
    "complaint": {...},
    "email_sent": true
}
```

---

#### GET `/api/admin/stats`
Get dashboard statistics.

**Response (200):**
```json
{
    "stats": {
        "total": 150,
        "by_status": {
            "Submitted": 30,
            "Reviewed": 25,
            "In Progress": 45,
            "Resolved": 50
        },
        "by_priority": {
            "HIGH": 20,
            "MEDIUM": 80,
            "LOW": 50
        },
        "by_category": {
            "Electricity": 25,
            "Drainage": 40,
            "Road": 35,
            "Garbage": 50
        }
    }
}
```

---

## 4. Data Flow Diagrams

### 4.1 Complaint Submission Flow

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Citizen    │────▶│   Frontend   │────▶│  POST /api/  │
│  Dashboard   │     │   (JS/HTML)  │     │  complaints  │
└──────────────┘     └──────────────┘     └──────┬───────┘
                                                  │
                     ┌────────────────────────────┼────────────────────────────┐
                     │           BACKEND (Flask)  ▼                            │
                     │  ┌─────────────────────────────────────────────────┐   │
                     │  │  1. Validate JWT token                          │   │
                     │  │  2. Parse form data & file upload               │   │
                     │  │  3. Call Priority Engine                        │   │
                     │  │  4. Save complaint to database                  │   │
                     │  │  5. Send confirmation email                     │   │
                     │  │  6. Return response                             │   │
                     │  └─────────────────────────────────────────────────┘   │
                     └────────────────────────────┬────────────────────────────┘
                                                  │
                                                  ▼
                     ┌──────────────┐     ┌──────────────┐
                     │   SQLite     │     │  Email Log   │
                     │   Database   │     │  (Console)   │
                     └──────────────┘     └──────────────┘
```

### 4.2 Admin Status Update Flow

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│    Admin     │────▶│   Update     │────▶│  PUT /api/   │
│  Dashboard   │     │   Modal      │     │admin/comp/{id}│
└──────────────┘     └──────────────┘     └──────┬───────┘
                                                  │
                     ┌────────────────────────────┼────────────────────────────┐
                     │           BACKEND (Flask)  ▼                            │
                     │  ┌─────────────────────────────────────────────────┐   │
                     │  │  1. Validate admin JWT token                    │   │
                     │  │  2. Update complaint status                     │   │
                     │  │  3. Add admin response                          │   │
                     │  │  4. Trigger email to citizen                    │   │
                     │  │  5. Log email to database                       │   │
                     │  │  6. Return success response                     │   │
                     │  └─────────────────────────────────────────────────┘   │
                     └────────────────────────────┬────────────────────────────┘
                                                  │
                              ┌────────────────────┼────────────────────┐
                              ▼                    ▼                    ▼
                     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
                     │   Update     │     │   Email      │     │  Citizen     │
                     │   Database   │     │   Service    │────▶│  Gets Email  │
                     └──────────────┘     └──────────────┘     └──────────────┘
```

### 4.3 Priority Calculation Flow

```
┌────────────────────────────────────────────────────────────┐
│                    PRIORITY ENGINE                          │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  INPUT                     PROCESSING           OUTPUT     │
│  ──────                    ──────────           ──────     │
│                                                            │
│  Category ──────┐                                          │
│                 │    ┌─────────────────┐                   │
│  Location ──────┼───▶│ Weight Lookup   │                   │
│                 │    │ + Calculation   ├──▶ Score (0-1)    │
│  Urgency ───────┤    └────────┬────────┘                   │
│                 │             │                            │
│  Has Image ─────┘             ▼         ┌──▶ Level (H/M/L) │
│                      ┌─────────────────┐│                  │
│                      │ Threshold Check ├┼──▶ Confidence %  │
│                      └─────────────────┘│                  │
│                                         └──▶ Explanation   │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

---

## 5. Authentication Flow

```
┌────────────────────────────────────────────────────────────────┐
│                     JWT AUTHENTICATION                          │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  1. LOGIN                         2. PROTECTED REQUEST         │
│  ───────                          ─────────────────            │
│                                                                │
│  ┌────────┐  Credentials   ┌────────┐                          │
│  │ Client │ ─────────────▶ │ Server │                          │
│  └────────┘                └────┬───┘                          │
│       ▲                        │ Validate                      │
│       │                        ▼                               │
│       │                   ┌────────┐                           │
│       └───── JWT Token ◀──│ Server │                           │
│                           └────────┘                           │
│                                                                │
│  ┌────────┐  Request +     ┌────────┐  Extract    ┌────────┐  │
│  │ Client │  Bearer Token  │ Server │  User ID    │Database│  │
│  │        │ ─────────────▶ │        │ ──────────▶ │        │  │
│  └────────┘                └────────┘             └────────┘  │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

---

## 6. File Structure Reference

| File | Purpose | Key Functions |
|------|---------|---------------|
| `app.py` | Entry point | Creates app, registers blueprints, initializes DB |
| `config.py` | Settings | Database URI, JWT config, upload settings |
| `models.py` | ORM Models | User, Admin, Complaint, EmailLog classes |
| `auth.py` | Auth routes | register(), login(), admin_login() |
| `complaints.py` | Citizen routes | submit_complaint(), get_complaints() |
| `admin.py` | Admin routes | get_all_complaints(), update_status() |
| `priority_engine.py` | AI module | calculate_priority(), rank_complaints() |
| `email_service.py` | Notifications | send_status_update_email() |

---

## 7. Running the Backend

```bash
# Install dependencies
pip install -r requirements.txt

# Start server
cd backend
python app.py

# Server runs at http://localhost:5000
# Health check: GET /api/health
```

**Default Admin Credentials:**
- Username: `admin`
- Password: `admin123`

---

*Backend is fully implemented and hackathon-ready!*
