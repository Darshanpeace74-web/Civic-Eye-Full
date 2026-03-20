# Civic Eye 🏛️

**AI-Powered Civic Issue Reporting and Prioritization System**

A hackathon-ready web application that allows citizens to report civic issues and authorities to manage and resolve them based on AI-calculated priority.

![Civic Eye](https://img.shields.io/badge/Status-Hackathon%20Ready-brightgreen)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Flask](https://img.shields.io/badge/Flask-2.3-lightgrey)

---

## 📋 Features

### Citizen Portal
- ✅ User registration with masked government ID
- ✅ Submit complaints with category, location, urgency
- ✅ GPS location auto-capture
- ✅ Image/document upload as evidence
- ✅ Real-time AI priority preview
- ✅ Track complaint status timeline

### Admin Portal
- ✅ Secure admin authentication
- ✅ Dashboard with statistics
- ✅ View all complaints sorted by priority
- ✅ Filter by status, priority, category
- ✅ Interactive map view with complaint locations
- ✅ Update status and send responses
- ✅ Email notifications to citizens

### AI Priority Engine
- ✅ Explainable rule-based scoring
- ✅ Weighted formula based on:
  - Location type (40%)
  - Issue severity (30%)
  - User urgency (20%)
  - Evidence presence (10%)
- ✅ Priority levels: HIGH, MEDIUM, LOW
- ✅ Confidence percentage

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or Download the project**
   ```bash
   cd "Civic Eye Full"
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Mac/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the backend server**
   ```bash
   cd backend
   python app.py
   ```
   
   The server will start at `http://localhost:5000`

5. **Open the frontend**
   
   Open `frontend/index.html` in your web browser.
   
   Or use a simple HTTP server:
   ```bash
   cd frontend
   python -m http.server 8080
   ```
   Then open `http://localhost:8080`

---

## 🔑 Demo Credentials

### Admin Login
| Username | Password |
|----------|----------|
| admin    | admin123 |

### Citizen Login
Register a new account or use previously registered credentials.

---

## 📁 Project Structure

```
Civic Eye Full/
├── backend/
│   ├── app.py              # Main Flask application
│   ├── config.py           # Configuration settings
│   ├── models.py           # Database models
│   ├── auth.py             # Authentication routes
│   ├── complaints.py       # Complaint routes
│   ├── admin.py            # Admin routes
│   ├── priority_engine.py  # AI priority calculation
│   ├── email_service.py    # Email notifications
│   └── uploads/            # Uploaded files
├── frontend/
│   ├── index.html          # Landing page
│   ├── citizen/
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── dashboard.html
│   │   └── status.html
│   ├── admin/
│   │   ├── login.html
│   │   └── dashboard.html
│   ├── css/styles.css
│   └── js/
│       ├── utils.js
│       └── auth.js
├── requirements.txt
└── README.md
```

---

## 🔌 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new citizen |
| POST | `/api/auth/login` | Citizen login |
| POST | `/api/admin/login` | Admin login |

### Complaints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/complaints` | Submit complaint |
| GET | `/api/complaints` | Get user's complaints |
| GET | `/api/complaints/<id>` | Get complaint details |

### Admin
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/admin/complaints` | Get all complaints |
| PUT | `/api/admin/complaints/<id>` | Update status |
| GET | `/api/admin/stats` | Dashboard statistics |

---

## 🧠 AI Priority Formula

```
Priority Score = (Location × 0.4) + (Severity × 0.3) + (Urgency × 0.2) + (Evidence × 0.1)
```

### Location Weights
| Location | Weight |
|----------|--------|
| Hospital/School | 1.0 |
| Residential | 0.7 |
| Public Road | 0.5 |

### Issue Severity Weights
| Category | Weight |
|----------|--------|
| Electricity | 1.0 |
| Drainage | 0.8 |
| Road | 0.6 |
| Garbage | 0.4 |

### Priority Levels
| Score | Level |
|-------|-------|
| ≥ 0.7 | HIGH |
| 0.4 - 0.7 | MEDIUM |
| < 0.4 | LOW |

---

## 📧 Email Notifications

For the hackathon demo, emails are:
1. Logged to `backend/email_log.txt`
2. Printed to console
3. Stored in database

In production, integrate with SMTP or email services like SendGrid.

---

## 🎯 Demo Flow

### Citizen Flow
1. Open landing page → Click "Report an Issue"
2. Register with email, password, masked government ID
3. Login → Submit a complaint with:
   - Category (Electricity, Drainage, etc.)
   - Location type (Near Hospital, Residential, etc.)
   - Urgency level (Low, Medium, High)
   - Description and optional photo
4. See AI priority preview instantly
5. Submit → Track status on "My Complaints" page

### Admin Flow
1. Go to Admin Portal → Login with demo credentials
2. Dashboard shows statistics and high-priority items
3. View all complaints → Filter by status/priority
4. Click complaint → View details → Update status
5. Add response message → Citizen receives email notification

---

## 🛠️ Tech Stack

- **Backend:** Python, Flask, SQLAlchemy
- **Frontend:** HTML5, CSS3, JavaScript
- **Database:** SQLite
- **Maps:** Leaflet.js + OpenStreetMap
- **AI:** Rule-based priority engine

---

## 🏆 Hackathon Highlights

- ✨ Modern, professional UI
- 🚀 Demo-ready in minutes
- 📊 Explainable AI with clear scoring
- 📍 GPS location capture
- 📧 Email notification system
- 🗺️ Interactive map view
- 📱 Responsive design

---

## 📄 License

This project is created for hackathon/educational purposes.

---

**Built with ❤️ for better civic engagement**
