# EventPass — Event Ticket Booking System

A full-stack Event Ticket Booking System built for the **Incubyte Software Craftsperson Apprenticeship — TDD Kata** assessment. The application enables users to discover upcoming events, search and filter by multiple criteria, book tickets with atomic seat-reservation guarantees, and manage cancellations, while providing administrators with full event and seat inventory management.

---

## Problem Statement

Event organizers and attendees need a reliable, transparent ticket-booking platform that prevents overselling under concurrent requests, enforces strict role-based access control between attendees and administrators, and maintains accurate booking histories and seat counts across bookings and cancellations.

## Project Objectives

- Build a clean, modular RESTful API with **Python** and **FastAPI** following **Test-Driven Development (Red-Green-Refactor)**.
- Enforce all core business rules on the backend (atomic seat updates, past-event protection, ownership checks, duplicate-code prevention, and secure password hashing).
- Deliver a responsive, modern single-page application using **React**, **Tailwind CSS**, **React Router**, and **Axios**.
- Maintain a transparent, authentic Git commit history with TDD progression and AI co-authorship attribution.

---

## Features

### User Features
- **Registration & Login**: Secure account creation and JWT-based authentication.
- **Event Dashboard**: Browse all upcoming events with real-time seat availability and pricing.
- **Search & Filtering**: Filter events by name, venue, category, date range, and price range.
- **Event Details & Booking**: View event details, calculate total price dynamically, book tickets, and receive instant confirmation. Booking is disabled for sold-out or already-started events.
- **My Bookings**: View personal booking history (`confirmed` / `cancelled`) and cancel eligible bookings before the event starts (automatically restoring seats).

### Admin Features
- **Admin Dashboard**: View all events (upcoming and past) in a management table.
- **Create & Update Events**: Add new events with unique event codes and edit existing event details.
- **Add Seats**: Increase available seat inventory for existing events.
- **Safe Event Deletion**: Delete events safely; events with active confirmed bookings are protected from accidental deletion.

---

## Technology Stack

- **Backend**: Python 3.11, FastAPI, SQLAlchemy 2.0, SQLite, PyJWT, bcrypt, Pydantic v2, Uvicorn
- **Frontend**: React 18, JavaScript, HTML5, CSS3, Tailwind CSS, React Router v7, Axios, Lucide Icons, Vite
- **Testing**: Pytest, FastAPI `TestClient`, pytest-cov, Vitest, React Testing Library, jsdom

---

## Application Architecture

```text
+---------------------------+          HTTP / JSON (JWT)          +-----------------------------+
|  React SPA (Vite + TW)    | <---------------------------------> |  FastAPI REST API           |
|  - AuthContext & Router   |                                     |  - Auth Router (/api/auth)  |
|  - Event Dashboard/Search |                                     |  - Events Router            |
|  - Booking & My Bookings  |                                     |  - Bookings Router          |
|  - Admin Dashboard        |                                     |  - JWT & RBAC Middleware    |
+---------------------------+                                     +--------------+--------------+
                                                                                 |
                                                                                 v SQLAlchemy ORM
                                                                  +-----------------------------+
                                                                  |  SQLite Database            |
                                                                  |  - users                    |
                                                                  |  - events                   |
                                                                  |  - bookings                 |
                                                                  +-----------------------------+
```

---

## Project Folder Structure

```text
.
├── .env.example
├── .gitignore
├── README.md
├── prompts/
│   └── antigravity_transcript.jsonl
├── screenshots/
│   ├── 01-login-page.png
│   ├── 02-registration-page.png
│   ├── 03-event-dashboard.png
│   ├── 04-event-details.png
│   ├── 05-booking-interface.png
│   ├── 06-my-bookings.png
│   └── 07-admin-dashboard.png
├── backend/
│   ├── pytest.ini
│   ├── requirements.txt
│   ├── app/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── seed.py
│   │   └── routers/
│   │       ├── __init__.py
│   │       ├── auth.py
│   │       ├── bookings.py
│   │       └── events.py
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       ├── test_auth.py
│       ├── test_bookings.py
│       ├── test_edge_cases.py
│       └── test_events.py
└── frontend/
    ├── index.html
    ├── package.json
    ├── postcss.config.js
    ├── tailwind.config.js
    ├── vite.config.js
    └── src/
        ├── App.jsx
        ├── index.css
        ├── main.jsx
        ├── setupTests.js
        ├── __tests__/
        │   └── App.test.jsx
        ├── api/
        │   └── client.js
        ├── components/
        │   ├── Navbar.jsx
        │   └── ProtectedRoute.jsx
        ├── context/
        │   └── AuthContext.jsx
        └── pages/
            ├── AddEventPage.jsx
            ├── AdminDashboardPage.jsx
            ├── EditEventPage.jsx
            ├── EventDetailsPage.jsx
            ├── HomePage.jsx
            ├── LoginPage.jsx
            ├── MyBookingsPage.jsx
            └── RegisterPage.jsx
```

---

## Installation & Setup

### Backend Installation

```bash
python -m venv backend/.venv
# Windows PowerShell:
backend/.venv/Scripts/Activate.ps1
# macOS/Linux:
# source backend/.venv/bin/activate

pip install -r backend/requirements.txt
```

### Frontend Installation

```bash
cd frontend
npm install
```

### Environment Variable Configuration

Copy `.env.example` to `.env` and update values as needed:

```bash
cp .env.example .env
```

Variables in `.env.example`:
- `SECRET_KEY`: Secret key for signing JWT tokens.
- `ALGORITHM`: JWT signing algorithm (`HS256`).
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration in minutes (`60`).
- `DATABASE_URL`: SQLAlchemy database URL (`sqlite:///./event_booking.db`).
- `CORS_ORIGINS`: Comma-separated allowed frontend origins (`http://localhost:5173,http://127.0.0.1:5173`).
- `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `ADMIN_NAME`: Optional credentials used by `app.seed` for local development.
- `VITE_API_BASE_URL`: Backend API URL for the React frontend (`http://localhost:8000/api`).

### Database Setup

Tables are automatically created on FastAPI startup via SQLAlchemy `Base.metadata.create_all(bind=engine)`. To populate a local admin account and sample upcoming events:

```bash
# From project root (Windows PowerShell):
$env:PYTHONPATH="backend"
backend/.venv/Scripts/python.exe -m app.seed
```

### Running the Application

1. **Start the Backend**:
   ```bash
   backend/.venv/Scripts/uvicorn.exe app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
   ```
2. **Start the Frontend**:
   ```bash
   npm --prefix frontend run dev -- --host 127.0.0.1 --port 5173
   ```
3. Open `http://127.0.0.1:5173` in your browser.

---

## API Endpoint Documentation

### Authentication
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Public | Register a new user (`user` role) |
| `POST` | `/api/auth/login` | Public | Authenticate and receive JWT access token |
| `GET` | `/api/auth/me` | Authenticated | Get currently authenticated user profile |

### Events
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/events` | Public | List all upcoming events (`include_past=true` optional) |
| `GET` | `/api/events/search` | Public | Search/filter by `name`, `venue`, `category`, `start_date`, `end_date`, `min_price`, `max_price` |
| `GET` | `/api/events/{id}` | Public | Get details of a specific event |
| `POST` | `/api/events` | Admin | Create a new event |
| `PUT` | `/api/events/{id}` | Admin | Update event information |
| `DELETE` | `/api/events/{id}` | Admin | Delete an event safely (blocked if confirmed bookings exist) |
| `POST` | `/api/events/{id}/add-seats` | Admin | Add seats to an existing event |

### Bookings
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/events/{id}/book` | Authenticated | Book `{"tickets": n}` seats atomically |
| `GET` | `/api/bookings/me` | Authenticated | List only the authenticated user's bookings |
| `POST` | `/api/bookings/{id}/cancel` | Owner | Cancel booking before event start and restore seats |

---

## Authentication & Authorization

- Passwords are salted and hashed with **bcrypt** (`app/auth.py`) and are never stored or returned in plain text.
- Login issues a signed **JWT** containing `sub` (user ID), `role`, and `exp`.
- `get_current_user` validates the `Authorization: Bearer <token>` header on protected endpoints.
- `require_admin` enforces `current_user.role == "admin"`, returning `403 Forbidden` to standard users.

---

## Database Schema

- **`users`**: `id` (PK), `name`, `email` (unique, indexed), `hashed_password`, `role` (`user` | `admin`), `created_at`
- **`events`**: `id` (PK), `event_code` (unique, indexed), `name`, `venue`, `category`, `date_time`, `price` (`>= 0`), `available_seats` (`>= 0`), `description`, `created_at`
- **`bookings`**: `id` (PK), `user_id` (FK -> `users.id`), `event_id` (FK -> `events.id`), `tickets` (`>= 1`), `total_price` (`>= 0`), `booking_time`, `status` (`confirmed` | `cancelled`)

---

## Business Rules

1. Duplicate `event_code` values are rejected (`409 Conflict`).
2. Duplicate registration emails are rejected (`409 Conflict`).
3. Ticket quantities must be whole integers `>= 1` (`422 Unprocessable Entity` otherwise).
4. Bookings exceeding `available_seats` are rejected (`400 Bad Request`) without modifying seat counts.
5. Past or already-started events cannot be booked (`400 Bad Request`).
6. Total booking price is computed server-side (`round(event.price * tickets, 2)`).
7. Overselling is prevented via an atomic conditional `UPDATE ... WHERE available_seats >= tickets` inside a database transaction.
8. Non-admin users receive `403 Forbidden` on admin endpoints.
9. Users cannot cancel another user's booking (`403 Forbidden`).
10. Cancelled bookings cannot be cancelled twice (`400 Bad Request`).
11. Bookings cannot be cancelled after the event starts (`400 Bad Request`).
12. Successful cancellation marks the booking `cancelled`, preserves the record, and restores `available_seats`.

---

## TDD Methodology

Development followed **Red-Green-Refactor**:
1. **RED**: Wrote failing Pytest tests in `backend/tests/test_auth.py`, `test_events.py`, `test_bookings.py`, and `test_edge_cases.py` before implementing each module.
2. **GREEN**: Implemented the minimal FastAPI routes, SQLAlchemy models, and Pydantic schemas to pass each test suite.
3. **REFACTOR**: Added safe deletion checks for active bookings, concurrency tests, and clean helper functions while keeping all tests green.

---

## Testing Instructions & Actual Test Report

### Backend Tests
```bash
backend/.venv/Scripts/pytest -c backend/pytest.ini backend/tests --cov=backend/app --cov-report=term-missing -v
```
- **Result**: **23 passed, 0 failed, 0 skipped**
- **Coverage**: **88% overall** across `backend/app` (100% on `models.py`, `schemas.py`, `config.py`, `routers/auth.py`; 95% on `routers/bookings.py` and `main.py`; 90% on `auth.py` and `routers/events.py`).

### Frontend Tests
```bash
npm --prefix frontend test
```
- **Result**: **5 passed, 0 failed, 0 skipped** (`src/__tests__/App.test.jsx` via Vitest + React Testing Library).

---

## Application Screenshots

| Login Page | Registration Page |
| :---: | :---: |
| ![Login Page](screenshots/01-login-page.png) | ![Registration Page](screenshots/02-registration-page.png) |

| Event Dashboard | Event Details |
| :---: | :---: |
| ![Event Dashboard](screenshots/03-event-dashboard.png) | ![Event Details](screenshots/04-event-details.png) |

| Booking Interface & Confirmation | My Bookings |
| :---: | :---: |
| ![Booking Interface](screenshots/05-booking-interface.png) | ![My Bookings](screenshots/06-my-bookings.png) |

| Admin Dashboard |
| :---: |
| ![Admin Dashboard](screenshots/07-admin-dashboard.png) |

---

## Git Workflow & Commit History

Commits follow Conventional Commits (`chore:`, `test:`, `feat:`, `docs:`) with TDD `test:` -> `feat:` pairs and `Co-authored-by: Antigravity <AI@users.noreply.github.com>` trailers on AI-assisted commits.

---

## My AI Usage

- **AI Tool Used**: Antigravity AI coding assistant.
- **Architecture**: Assisted in structuring the FastAPI + SQLAlchemy backend, atomic seat-reservation query pattern, and React Router + Tailwind CSS frontend layout.
- **Tests**: Assisted in writing Pytest RED-phase test suites (`test_auth.py`, `test_events.py`, `test_bookings.py`, `test_edge_cases.py`), concurrency tests, and Vitest component tests.
- **Debugging**: Helped diagnose SQLite timezone-naive datetime normalization, safe deletion foreign-key constraints when cancelling bookings, and SPA navigation selectors during headless-Chrome E2E verification.
- **Review & Verification**: Every endpoint, business rule, unit/integration test, production Vite build, and headless-Chrome end-to-end flow was executed and verified locally against the running FastAPI and React servers.
- **Impact on Speed & Quality**: Accelerated scaffolding and test coverage while preserving strict TDD discipline and clean modular boundaries.
