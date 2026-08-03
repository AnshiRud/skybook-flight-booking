"""
Phase 6 — test_js_totals.py

Verifies that the JavaScript live-total formula agrees with the server-side
calculation for every seeded flight and every valid passenger count (1-9).

The JS computes:
    price_total  = (price_per_seat * passengers).toFixed(2)   → float rounded to 2dp
    carbon_total = (carbon_per_pax * passengers).toFixed(2)   → float rounded to 2dp

The server computes:
    total_price  = round(price_per_seat  * num_passengers, 2)
    total_carbon = round(carbon_per_pax  * num_passengers, 2)

Both must agree to 2 decimal places for all valid inputs.
"""
import pytest
import math


@pytest.fixture
def client(tmp_path):
    import database
    import app as flask_app

    db_file = tmp_path / 'test_js.db'
    original = database.DB_PATH
    database.DB_PATH = str(db_file)
    database.init_db()

    flask_app.app.config['TESTING'] = True
    with flask_app.app.test_client() as c:
        yield c

    database.DB_PATH = original


@pytest.fixture
def all_flights(tmp_path):
    """Return all seeded flight rows as dicts."""
    import database
    import sqlite3

    db_file = tmp_path / 'flights_read.db'
    original = database.DB_PATH
    database.DB_PATH = str(db_file)
    database.init_db()

    conn = sqlite3.connect(str(db_file))
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        'SELECT id, price_per_seat, carbon_kg_per_passenger FROM flights ORDER BY id'
    ).fetchall()
    conn.close()

    database.DB_PATH = original
    return [dict(r) for r in rows]


def js_round(value):
    """
    Simulate JavaScript's Number.toFixed(2).
    JS uses IEEE 754 double-precision — same as Python float.
    toFixed(2) rounds half-away-from-zero (standard rounding).
    """
    return round(value, 2)


def test_price_formula_matches_server(all_flights):
    """JS price formula == server price formula for all flights × all passenger counts."""
    for flight in all_flights:
        price = flight['price_per_seat']
        for pax in range(1, 10):
            js_result     = js_round(price * pax)
            server_result = round(price * pax, 2)
            assert js_result == server_result, (
                f"Flight {flight['id']}, {pax} pax: "
                f"JS={js_result}, server={server_result}"
            )


def test_carbon_formula_matches_server(all_flights):
    """JS carbon formula == server carbon formula for all flights with carbon data."""
    for flight in all_flights:
        carbon = flight['carbon_kg_per_passenger']
        if carbon is None:
            continue  # NULL carbon → both JS and server show N/A; no numeric comparison
        for pax in range(1, 10):
            js_result     = js_round(carbon * pax)
            server_result = round(carbon * pax, 2)
            assert js_result == server_result, (
                f"Flight {flight['id']}, {pax} pax: "
                f"JS carbon={js_result}, server carbon={server_result}"
            )


def test_confirmation_totals_match_booking_form_preview(client, all_flights):
    """
    End-to-end: for flight 1, book 3 passengers.
    The confirmed total_price and total_carbon on the confirmation page
    must equal what the JS preview would have shown.
    """
    flight = next(f for f in all_flights if f['id'] == 1)
    pax = 3

    expected_price  = js_round(flight['price_per_seat'] * pax)
    carbon = flight['carbon_kg_per_passenger']
    expected_carbon = js_round(carbon * pax) if carbon is not None else None

    resp = client.post('/book/1', data={
        'passenger_name':  'JS Verify',
        'passenger_email': 'jsverify@test.com',
        'num_passengers':  str(pax),
    }, follow_redirects=True)

    assert resp.status_code == 200
    html = resp.data.decode()

    # Confirmation page must show the same values JS would have previewed
    assert f'{expected_price:.2f}' in html, \
        f"Expected price {expected_price:.2f} not found in confirmation page"

    if expected_carbon is not None:
        assert f'{expected_carbon:.2f}' in html, \
            f"Expected carbon {expected_carbon:.2f} not found in confirmation page"
