import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'flights.db')


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS flights (
            id                      INTEGER PRIMARY KEY AUTOINCREMENT,
            flight_number           TEXT    NOT NULL UNIQUE,
            departure_city          TEXT    NOT NULL,
            arrival_city            TEXT    NOT NULL,
            departure_date          TEXT    NOT NULL,
            departure_time          TEXT    NOT NULL,
            available_seats         INTEGER NOT NULL,
            price_per_seat          REAL    NOT NULL,
            carbon_kg_per_passenger REAL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            confirmation_number TEXT    NOT NULL UNIQUE,
            flight_id           INTEGER NOT NULL REFERENCES flights(id),
            passenger_name      TEXT    NOT NULL,
            passenger_email     TEXT    NOT NULL,
            num_passengers      INTEGER NOT NULL,
            total_price         REAL    NOT NULL,
            total_carbon        REAL,
            created_at          TEXT    NOT NULL
        )
    """)

    count = conn.execute("SELECT COUNT(*) FROM flights").fetchone()[0]
    if count == 0:
        flights = [
            ('AA101',  'New York (JFK)',      'Los Angeles (LAX)',    '2026-09-01', '07:00', 120, 189.99, 112.50),
            ('UA202',  'Los Angeles (LAX)',   'Chicago (ORD)',        '2026-09-02', '09:30',  95, 145.00,  98.30),
            ('DL303',  'Chicago (ORD)',       'Miami (MIA)',          '2026-09-03', '13:15',  80, 129.50,  87.20),
            ('AA404',  'Miami (MIA)',         'New York (JFK)',       '2026-09-04', '06:45', 110, 175.00, 105.00),
            ('UA505',  'San Francisco (SFO)', 'Seattle (SEA)',        '2026-09-05', '10:00',  60,  89.00,  45.80),
            ('WN606',  'Seattle (SEA)',       'Denver (DEN)',         '2026-09-06', '14:20',  75, 119.00,  72.40),
            ('DL707',  'Denver (DEN)',        'Dallas (DFW)',         '2026-09-07', '08:50',  90,  99.00,  63.10),
            ('AA808',  'Dallas (DFW)',        'Boston (BOS)',         '2026-09-08', '16:00', 100, 159.00, 103.70),
            ('UA909',  'Boston (BOS)',        'San Francisco (SFO)', '2026-09-09', '11:30',  85, 210.00, 135.60),
            ('DL1010', 'Atlanta (ATL)',       'Phoenix (PHX)',        '2026-09-10', '15:45',  70, 134.50,  91.00),
        ]
        conn.executemany("""
            INSERT INTO flights
                (flight_number, departure_city, arrival_city, departure_date, departure_time,
                 available_seats, price_per_seat, carbon_kg_per_passenger)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, flights)
        conn.commit()

    conn.close()


if __name__ == "__main__":
    init_db()
    print("Database initialised successfully.")
