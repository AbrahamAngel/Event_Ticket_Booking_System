# 🎫 Event Ticket Booking System

A full-stack event ticket booking platform built with **Django REST Framework** and **React + Tailwind CSS**, developed using **Test-Driven Development (TDD)**.

## 🌐 Live Demo

- **Frontend:** [https://event-ticket-booking-system-zeta-six.vercel.app](https://event-ticket-booking-system-zeta-six.vercel.app)
- **Backend API:** [https://event-ticket-booking-system-ccuz.onrender.com/api/](https://event-ticket-booking-system-ccuz.onrender.com/api/)

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 5, Django REST Framework |
| Frontend | React 18, Vite, Tailwind CSS |
| Database | PostgreSQL 16 (via Docker) |
| Auth | JWT (djangorestframework-simplejwt) |
| Testing | pytest, pytest-django |
| Deployment | Render (Backend), Vercel (Frontend) |

## Features

### For Users
- **Register & Login** with JWT authentication
- **Browse upcoming events** with search and filters (name, venue, category, price, date)
- **Book tickets** with real-time seat availability
- **Cancel bookings** before event starts (seats auto-restored)
- **View booking history**

### For Admins
- **Create, update, delete events**
- **Add seats** to existing events
- Full CRUD with validation (unique event codes, category enforcement)

### Technical Highlights
- Atomic database transactions for booking/cancellation (no race conditions)
- JWT tokens with auto-refresh on the frontend
- Paginated API responses
- CORS configured for frontend-backend communication
- Docker Compose for PostgreSQL

## Setup Instructions

### Prerequisites
- Python 3.10+
- Node.js 18+
- Docker & Docker Compose

### 1. Clone the repository

```bash
git clone https://github.com/AbrahamAngel/Event_Ticket_Booking_System.git
cd Event_Ticket_Booking_System
```

### 2. Start PostgreSQL

```bash
docker-compose up -d
```

### 3. Backend setup

```bash
python -m venv etb_env
# Windows
etb_env\Scripts\activate
# Linux/Mac
source etb_env/bin/activate

pip install -r requirements.txt
```

Create a `.env` file in the project root (see `.env.example`):

```env
SECRET_KEY=your-secret-key-here
DB_NAME=event_booking_db
DB_USER=postgres
DB_PASSWORD=postgres123
DB_HOST=localhost
DB_PORT=5432
DEBUG=True
```

Run migrations and start the server:

```bash
cd src
python manage.py migrate
python manage.py createsuperuser  # for admin access
python manage.py runserver
```

### 4. Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`, backend at `http://localhost:8000`.

### 5. Run tests

```bash
cd src
python -m pytest events/ bookings/ -v
```

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/register/` | No | Register new user |
| POST | `/api/auth/login/` | No | Get JWT tokens |
| GET | `/api/events/` | No | List upcoming events |
| POST | `/api/events/` | Admin | Create event |
| GET | `/api/events/:id/` | No | Event details |
| PUT | `/api/events/:id/` | Admin | Update event |
| DELETE | `/api/events/:id/` | Admin | Delete event |
| GET | `/api/events/search/` | No | Search/filter events |
| POST | `/api/events/:id/add-seats/` | Admin | Add seats to event |
| POST | `/api/events/:id/book/` | User | Book tickets |
| GET | `/api/bookings/me/` | User | My bookings |
| POST | `/api/bookings/:id/cancel/` | User | Cancel booking |

## Project Structure

```
Event_Ticket_Booking/
├── src/
│   ├── etb_system/          # Django project settings
│   │   ├── settings.py
│   │   └── urls.py
│   ├── events/              # Events + Auth app
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── test_auth.py
│   │   ├── test_events.py
│   │   └── test_search.py
│   ├── bookings/            # Bookings app
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── test_bookings.py
│   └── manage.py
├── frontend/                # React SPA
│   ├── src/
│   │   ├── api.js           # Axios API layer
│   │   ├── context/         # Auth context
│   │   ├── components/      # Navbar
│   │   └── pages/           # Login, Register, Events, Bookings
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml
├── requirements.txt
├── pytest.ini
└── README.md
```

## TDD Approach

This project was built using **Red-Green-Refactor**:

1. **RED** — Write failing tests first (committed with failing test output)
2. **GREEN** — Implement minimum code to pass tests (committed when all pass)
3. **Refactor** — Clean up while keeping tests green

Each commit in the git history demonstrates this cycle. Test files were committed before their implementations.

### Test Coverage
- **7 auth tests** — registration validation, login, error handling
- **11 event CRUD tests** — admin permissions, duplicate codes, filtering
- **6 search tests** — name, venue, category, price range, date range
- **14 booking tests** — booking flow, cancellation, seat management, permissions

**Total: 38 tests**, all passing.

## My AI Usage

This project was built collaboratively with **Claude (Anthropic)**. AI was used as a pair-programming partner throughout development.

### How AI was used:
- **TDD guidance** — AI suggested test cases for each feature, ensuring comprehensive coverage before implementation
- **Code generation** — Backend models, serializers, views, and frontend React components were generated with AI assistance
- **Best practices** — Atomic transactions for bookings, JWT token customization, proper error handling

### What I did independently:
- Set up the development environment (Python venv, Docker, Git)
- Made technology choices based on my comfort level
- Reviewed and understood every line of generated code
- Ran tests and debugged environment-specific issues
- Managed git workflow and commit history

### AI tool used:
- **Claude** by Anthropic (via claude.ai)

All commits include `Co-authored-by: Claude <noreply@anthropic.com>` for transparency.