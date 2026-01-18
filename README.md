# Ticketmaster MVP

A ticket booking application with event search, interactive seat selection, and reservation flow.

## Project Structure

```
ticketmaster/
├── backend/          # Python FastAPI backend
│   ├── main.py
│   └── requirements.txt
└── frontend/         # Static HTML/CSS/JS frontend
    ├── index.html    # Event search page
    ├── event.html    # Event details with seat map
    ├── booking.html  # Booking confirmation
    ├── login.html    # User authentication
    ├── css/          # Stylesheets
    └── js/           # Client-side JavaScript
```

## Features

- Event search by keyword and category (music, sports, theater)
- Interactive seat map for seat selection
- Seat reservation and booking flow
- User authentication

## Tech Stack

**Backend:**
- FastAPI
- SQLAlchemy (async)
- PostgreSQL (asyncpg)
- Redis
- JWT authentication (python-jose)

**Frontend:**
- Vanilla HTML/CSS/JavaScript

## Getting Started

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend

Serve the `frontend` directory with any static file server, or open `index.html` directly in a browser.

## License

MIT
