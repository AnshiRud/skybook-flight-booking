# SkyBook — Simple Flight Booking App

A beginner-friendly flight booking web application built with Python and Flask. Users browse a list of preloaded flights, select one, enter passenger details, and receive a unique confirmation number. A carbon-footprint estimator shows the estimated CO₂ impact of each booking.

---

## Technologies Used

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask 3 |
| Database | SQLite (via Python's built-in `sqlite3` module) |
| Templating | Jinja2 (server-rendered HTML) |
| Styling | Vanilla CSS |
| Frontend logic | Minimal vanilla JavaScript (live price/carbon preview only) |
| Testing | pytest |

No external frontend frameworks (React, Vue, etc.) are used. All page rendering happens on the server.

---

## Core Booking Flow

1. Visit the home page — browse all 10 available flights with route, date, time, seat count, price, and CO₂ estimate.
2. Click **Book Now** on any flight.
3. Enter your name, email, and number of passengers (1–9).
4. Submit — the server validates the form, saves the booking to SQLite, and decrements the available seat count.
5. View the confirmation page showing your unique 8-character confirmation number, total price, and total carbon estimate.

---

## Carbon-Footprint Estimator

Each flight stores an estimated CO₂ figure in **kg per passenger**. On the booking form, a live JavaScript preview updates the total carbon estimate as you change the passenger count:

```
Total CO₂ = carbon_kg_per_passenger × num_passengers
```

The same calculation runs server-side on form submission and is stored with the booking. The result is displayed on the confirmation page rounded to two decimal places.

---

## Database

SQLite with exactly two tables:

- **`flights`** — 10 preloaded US domestic routes (September 2026), each with a flight number, route, date, time, available seats, price per seat, and carbon estimate.
- **`bookings`** — one row per completed booking, storing the confirmation number, passenger details, totals, and a UTC timestamp.

The database file (`flights.db`) is created automatically on first run. Available seats are decremented atomically with each successful booking.

### Seeded Flights

| Flight | Route | Date | Price/seat | CO₂/pax |
|---|---|---|---|---|
| AA101 | New York (JFK) → Los Angeles (LAX) | 2026-09-01 | $189.99 | 112.50 kg |
| UA202 | Los Angeles (LAX) → Chicago (ORD) | 2026-09-02 | $145.00 | 98.30 kg |
| DL303 | Chicago (ORD) → Miami (MIA) | 2026-09-03 | $129.50 | 87.20 kg |
| AA404 | Miami (MIA) → New York (JFK) | 2026-09-04 | $175.00 | 105.00 kg |
| UA505 | San Francisco (SFO) → Seattle (SEA) | 2026-09-05 | $89.00 | 45.80 kg |
| WN606 | Seattle (SEA) → Denver (DEN) | 2026-09-06 | $119.00 | 72.40 kg |
| DL707 | Denver (DEN) → Dallas (DFW) | 2026-09-07 | $99.00 | 63.10 kg |
| AA808 | Dallas (DFW) → Boston (BOS) | 2026-09-08 | $159.00 | 103.70 kg |
| UA909 | Boston (BOS) → San Francisco (SFO) | 2026-09-09 | $210.00 | 135.60 kg |
| DL1010 | Atlanta (ATL) → Phoenix (PHX) | 2026-09-10 | $134.50 | 91.00 kg |

---

## Local Setup and Run

### Prerequisites

- Python 3.10 or newer
- Git (optional, for cloning)

### 1. Clone or download the project

```bash
git clone <repo-url>
cd flight-booking-app
```

### 2. Create and activate a virtual environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
flask --app app run
```

The app starts at **http://127.0.0.1:5000**. The database and seed data are created automatically on first request.

### 5. Run the test suite

```bash
pytest tests/ -v
```

---

## Project Structure

```
flight-booking-app/
├── app.py              # Flask routes and booking logic
├── database.py         # SQLite schema, seed data, connection helper
├── requirements.txt    # Python dependencies
├── templates/
│   ├── base.html       # Shared layout
│   ├── index.html      # Flight list (home page)
│   ├── book.html       # Booking form
│   ├── confirmation.html  # Booking confirmation
│   └── error.html      # 404 / 500 error page
├── static/
│   ├── style.css       # All styles
│   └── booking.js      # Live price/carbon preview
└── tests/
    ├── test_booking.py     # Booking flow integration tests
    └── test_js_totals.py   # JS/server calculation agreement tests
```
