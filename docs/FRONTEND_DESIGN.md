# Frontend Design Documentation

## Civic Eye - Web UI Architecture

---

## 1. Page List

| # | Page | Path | Purpose |
|---|------|------|---------|
| 1 | Landing Page | `index.html` | Hero, features, CTAs |
| 2 | Citizen Login | `citizen/login.html` | Email/password login |
| 3 | Citizen Register | `citizen/register.html` | New account signup |
| 4 | Citizen Dashboard | `citizen/dashboard.html` | Complaint submission form |
| 5 | Complaint Status | `citizen/status.html` | View complaints & timeline |
| 6 | Admin Login | `admin/login.html` | Admin authentication |
| 7 | Admin Dashboard | `admin/dashboard.html` | Manage all complaints |

---

## 2. Folder Structure

```
frontend/
├── index.html                  # Landing page
├── css/
│   └── styles.css              # Complete design system
├── js/
│   ├── utils.js                # API helpers, auth, utilities
│   └── auth.js                 # Auto-redirect logic
├── citizen/
│   ├── login.html              # Citizen login
│   ├── register.html           # Citizen registration
│   ├── dashboard.html          # Submit complaint
│   └── status.html             # View complaints
└── admin/
    ├── login.html              # Admin login
    └── dashboard.html          # Admin console
```

---

## 3. UI Flow Diagrams

### 3.1 Citizen Journey

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Landing   │────▶│   Login/    │────▶│  Dashboard  │
│    Page     │     │  Register   │     │ (Submit)    │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                               │
                                               ▼
                                        ┌─────────────┐
                                        │   Status    │
                                        │  (Track)    │
                                        └─────────────┘
```

**Flow Description:**
1. User lands on homepage → Clicks "Report an Issue"
2. If not logged in → Redirected to Login/Register
3. After login → Dashboard with complaint form
4. Submit complaint → Auto GPS + file upload
5. View "My Complaints" → See status timeline

### 3.2 Admin Journey

```
┌─────────────┐     ┌─────────────┐
│   Admin     │────▶│   Admin     │
│   Login     │     │  Dashboard  │
└─────────────┘     └──────┬──────┘
                           │
           ┌───────────────┼───────────────┐
           ▼               ▼               ▼
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │  Overview   │ │ Complaints  │ │  Map View   │
    │   Stats     │ │   Table     │ │  (Markers)  │
    └─────────────┘ └──────┬──────┘ └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   Update    │
                    │   Modal     │
                    └─────────────┘
```

**Flow Description:**
1. Admin logs in with credentials
2. Dashboard shows stats + high-priority items
3. "All Complaints" → Filterable table
4. "Map View" → Complaints on map
5. Click complaint → View details → Update status

---

## 4. Component Breakdown

### 4.1 Landing Page (`index.html`)

```
┌──────────────────────────────────────────────────────────┐
│  NAVBAR: Logo | Features | How It Works | [Login] [Admin]│
├──────────────────────────────────────────────────────────┤
│                                                          │
│                    HERO SECTION                          │
│                                                          │
│            "Report Civic Issues Instantly"               │
│                                                          │
│            [Report Issue]  [Track Status]                │
│                                                          │
├──────────────────────────────────────────────────────────┤
│                    FEATURES (3 cards)                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐               │
│  │ AI       │  │ Real-    │  │ Direct   │               │
│  │ Priority │  │ time     │  │ Response │               │
│  │          │  │ Tracking │  │          │               │
│  └──────────┘  └──────────┘  └──────────┘               │
├──────────────────────────────────────────────────────────┤
│                 HOW IT WORKS (4 steps)                   │
│    1. Report → 2. AI Analysis → 3. Assigned → 4. Resolved│
├──────────────────────────────────────────────────────────┤
│                    CATEGORIES                            │
│  ⚡ Electricity  🌊 Drainage  🛣️ Road  🗑️ Garbage        │
├──────────────────────────────────────────────────────────┤
│                    FOOTER                                │
└──────────────────────────────────────────────────────────┘
```

### 4.2 Citizen Dashboard (`citizen/dashboard.html`)

```
┌──────────────────────────────────────────────────────────┐
│  NAVBAR: Logo | New Complaint | My Complaints | [Logout] │
├──────────────────────────────────────────────────────────┤
│  Page Header: "Report New Issue"                         │
├─────────────────────────────────┬────────────────────────┤
│                                 │                        │
│  COMPLAINT FORM                 │  SIDEBAR               │
│  ──────────────                 │  ───────               │
│  ┌───────────────────────────┐  │  ┌──────────────────┐  │
│  │ Category [Dropdown]       │  │  │ GPS STATUS       │  │
│  ├───────────────────────────┤  │  │ ✓ Location       │  │
│  │ Location Type [Dropdown]  │  │  │   Captured       │  │
│  ├───────────────────────────┤  │  └──────────────────┘  │
│  │ Urgency [Low|Medium|High] │  │                        │
│  ├───────────────────────────┤  │  ┌──────────────────┐  │
│  │ Description [Textarea]    │  │  │ PRIORITY PREVIEW │  │
│  ├───────────────────────────┤  │  │                  │  │
│  │ Address [Text]            │  │  │ MEDIUM (65%)     │  │
│  ├───────────────────────────┤  │  │ ████████░░       │  │
│  │ File Upload [Image/Doc]   │  │  └──────────────────┘  │
│  ├───────────────────────────┤  │                        │
│  │ [Submit Complaint]        │  │  ┌──────────────────┐  │
│  └───────────────────────────┘  │  │ TIPS             │  │
│                                 │  │ • Add photos     │  │
│                                 │  │ • Be specific    │  │
│                                 │  └──────────────────┘  │
└─────────────────────────────────┴────────────────────────┘
```

### 4.3 Admin Dashboard (`admin/dashboard.html`)

```
┌──────────────────────────────────────────────────────────┐
│                    SIDEBAR                               │
│  ┌──────────────┐  ┌─────────────────────────────────────┤
│  │ Civic Eye    │  │  MAIN CONTENT                       │
│  ├──────────────┤  ├─────────────────────────────────────┤
│  │ Dashboard    │  │  STATS GRID                         │
│  │ Complaints   │  │  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐   │
│  │ Map View     │  │  │ 150 │ │ 20  │ │ 55  │ │ 50  │   │
│  ├──────────────┤  │  │Total│ │HIGH │ │Pend │ │Done │   │
│  │              │  │  └─────┘ └─────┘ └─────┘ └─────┘   │
│  │              │  ├─────────────────────────────────────┤
│  │              │  │  HIGH PRIORITY COMPLAINTS           │
│  │              │  │  ┌─────────────────────────────┐   │
│  │              │  │  │ ⚡ Electricity - Hospital   │   │
│  │              │  │  │ 🌊 Drainage - School        │   │
│  │              │  │  │ 🛣️ Road - Residential       │   │
│  ├──────────────┤  │  └─────────────────────────────┘   │
│  │ Admin        │  │                                     │
│  │ [Logout]     │  │                                     │
│  └──────────────┘  └─────────────────────────────────────┘
└──────────────────────────────────────────────────────────┘
```

---

## 5. Design System

### 5.1 Color Palette

```css
/* Primary */
--primary: #2563eb;       /* Blue - main actions */
--primary-dark: #1e40af;  /* Hover states */

/* Status Colors */
--success: #22c55e;       /* LOW priority, Resolved */
--warning: #f59e0b;       /* MEDIUM priority */
--danger: #ef4444;        /* HIGH priority */

/* Neutrals */
--gray-50: #f9fafb;       /* Backgrounds */
--gray-900: #111827;      /* Text */
```

### 5.2 Typography

```css
font-family: 'Inter', sans-serif;

/* Headings */
h1: 2.5rem, bold
h2: 2rem, semibold
h3: 1.5rem, semibold

/* Body */
body: 1rem, regular
small: 0.875rem, regular
```

### 5.3 Components

| Component | Usage |
|-----------|-------|
| `.btn-primary` | Submit, main actions |
| `.btn-secondary` | Cancel, secondary actions |
| `.card` | Content containers |
| `.badge` | Status/priority labels |
| `.form-input` | Text inputs |
| `.form-select` | Dropdowns |
| `.table` | Data tables |
| `.modal` | Dialogs |

---

## 6. Key Features Implementation

### 6.1 Auto GPS Capture

```javascript
// Called on page load
function getLocation() {
    navigator.geolocation.getCurrentPosition(
        (position) => {
            document.getElementById('latitude').value = position.coords.latitude;
            document.getElementById('longitude').value = position.coords.longitude;
            showLocationSuccess();
        },
        (error) => {
            showLocationError(error.message);
        }
    );
}
```

### 6.2 File Upload with Preview

```javascript
// Handle file selection
fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onload = (e) => showImagePreview(e.target.result);
        reader.readAsDataURL(file);
    }
});
```

### 6.3 Priority Preview (Real-time)

```javascript
// Updates as user fills form
function updatePriorityPreview() {
    const category = document.getElementById('category').value;
    const location = document.getElementById('locationType').value;
    const urgency = document.querySelector('input[name="urgency"]:checked').value;
    const hasFile = fileInput.files.length > 0;
    
    // Calculate using same formula as backend
    const score = calculatePriority(category, location, urgency, hasFile);
    displayPriorityBadge(score);
}
```

### 6.4 Status Timeline

```html
<div class="timeline">
    <div class="timeline-item completed">
        <div class="timeline-dot"></div>
        <div class="timeline-content">
            <h4>Submitted</h4>
            <span>Feb 5, 10:30 AM</span>
        </div>
    </div>
    <div class="timeline-item active">
        <div class="timeline-dot"></div>
        <div class="timeline-content">
            <h4>In Progress</h4>
        </div>
    </div>
    ...
</div>
```

---

## 7. Responsive Design

```css
/* Mobile First */
@media (max-width: 768px) {
    .navbar-nav { display: none; }
    .dashboard { grid-template-columns: 1fr; }
    .sidebar { position: fixed; transform: translateX(-100%); }
}
```

---

## 8. External Dependencies

| Library | Purpose | CDN |
|---------|---------|-----|
| Inter Font | Typography | Google Fonts |
| Font Awesome | Icons | cdnjs |
| Leaflet.js | Maps | unpkg |

---

## 9. File Summary

| File | Lines | Purpose |
|------|-------|---------|
| `styles.css` | ~630 | Complete design system |
| `utils.js` | ~240 | API calls, auth, helpers |
| `index.html` | ~275 | Landing page |
| `citizen/dashboard.html` | ~400 | Complaint form |
| `citizen/status.html` | ~350 | Tracking page |
| `admin/dashboard.html` | ~550 | Admin console |

---

*Frontend is fully implemented and hackathon-ready!*
