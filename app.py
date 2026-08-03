import re
import random
import string
from datetime import datetime, timezone
from flask import Flask, render_template, redirect, url_for, abort, request
from database import get_db_connection, init_db

app = Flask(__name__)
app.secret_key = 'dev-secret-key-change-in-production'


def generate_confirmation_number(conn):
    chars = string.ascii_uppercase + string.digits
    for _ in range(5):
        candidate = ''.join(random.choices(chars, k=8))
        count = conn.execute(
            'SELECT COUNT(*) FROM bookings WHERE confirmation_number = ?',
            (candidate,)
        ).fetchone()[0]
        if count == 0:
            return candidate
    return None  # all 5 attempts collided — extremely unlikely


@app.route('/')
def index():
    conn = get_db_connection()
    try:
        flights = conn.execute(
            'SELECT * FROM flights ORDER BY departure_date, departure_time'
        ).fetchall()
        if not flights:
            init_db()
            flights = conn.execute(
                'SELECT * FROM flights ORDER BY departure_date, departure_time'
            ).fetchall()
    finally:
        conn.close()
    return render_template('index.html', flights=flights)


@app.route('/book/<int:flight_id>', methods=['GET', 'POST'])
def book_flight(flight_id):
    conn = get_db_connection()
    try:
        flight = conn.execute(
            'SELECT * FROM flights WHERE id = ?', (flight_id,)
        ).fetchone()
        if flight is None:
            abort(404)

        if request.method == 'GET':
            return render_template('book.html', flight=flight, errors={}, form_values={})

        # POST — validate and save booking
        passenger_name     = request.form.get('passenger_name', '').strip()
        passenger_email    = request.form.get('passenger_email', '').strip()
        num_passengers_raw = request.form.get('num_passengers', '').strip()

        errors = {}

        if not passenger_name:
            errors['passenger_name'] = 'Passenger name is required.'
        elif len(passenger_name) > 100:
            errors['passenger_name'] = 'Passenger name must be 100 characters or fewer.'

        if not passenger_email:
            errors['passenger_email'] = 'Email address is required.'
        elif len(passenger_email) > 254:
            errors['passenger_email'] = 'Email address must be 254 characters or fewer.'
        elif not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', passenger_email):
            errors['passenger_email'] = 'Please enter a valid email address.'

        num_passengers = None
        try:
            num_passengers = int(num_passengers_raw)
        except ValueError:
            errors['num_passengers'] = 'Number of passengers must be a whole number.'
        else:
            if not (1 <= num_passengers <= 9):
                errors['num_passengers'] = 'Number of passengers must be between 1 and 9.'
            elif num_passengers > flight['available_seats']:
                errors['num_passengers'] = (
                    f"Only {flight['available_seats']} seat(s) available on this flight."
                )

        if errors:
            return render_template('book.html', flight=flight, errors=errors, form_values=request.form)

        confirmation_number = generate_confirmation_number(conn)
        if confirmation_number is None:
            errors['general'] = 'Could not generate a unique confirmation number. Please try again.'
            return render_template('book.html', flight=flight, errors=errors, form_values=request.form)

        total_price  = round(flight['price_per_seat'] * num_passengers, 2)
        carbon       = flight['carbon_kg_per_passenger']
        total_carbon = round(carbon * num_passengers, 2) if carbon is not None else None
        created_at   = datetime.now(timezone.utc).isoformat()

        try:
            with conn:
                conn.execute(
                    '''INSERT INTO bookings
                       (confirmation_number, flight_id, passenger_name, passenger_email,
                        num_passengers, total_price, total_carbon, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                    (confirmation_number, flight_id, passenger_name, passenger_email,
                     num_passengers, total_price, total_carbon, created_at)
                )
                conn.execute(
                    'UPDATE flights SET available_seats = available_seats - ? WHERE id = ?',
                    (num_passengers, flight_id)
                )
        except Exception:
            errors['general'] = 'Booking could not be saved. Please try again.'
            return render_template('book.html', flight=flight, errors=errors, form_values=request.form)

        return redirect(url_for('confirmation', confirmation_number=confirmation_number))

    finally:
        conn.close()


@app.route('/confirmation/<confirmation_number>')
def confirmation(confirmation_number):
    conn = get_db_connection()
    try:
        booking = conn.execute(
            '''SELECT b.*, f.flight_number, f.departure_city, f.arrival_city,
                      f.departure_date, f.departure_time, f.carbon_kg_per_passenger
               FROM bookings b
               JOIN flights f ON b.flight_id = f.id
               WHERE b.confirmation_number = ?''',
            (confirmation_number,)
        ).fetchone()
    finally:
        conn.close()
    if booking is None:
        abort(404)
    return render_template('confirmation.html', booking=booking)


@app.errorhandler(404)
def not_found(e):
    return render_template('error.html', message='Page not found.', code=404), 404


@app.errorhandler(500)
def server_error(e):
    return render_template('error.html', message='Something went wrong on our end.', code=500), 500
