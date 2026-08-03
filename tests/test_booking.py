import pytest
import tempfile
import os


@pytest.fixture
def client(tmp_path):
    import database
    import app as flask_app

    # Point the DB at a temp file for this test
    db_file = tmp_path / 'test_flights.db'
    original_path = database.DB_PATH
    database.DB_PATH = str(db_file)

    # Seed the DB
    database.init_db()

    flask_app.app.config['TESTING'] = True
    flask_app.app.config['WTF_CSRF_ENABLED'] = False

    with flask_app.app.test_client() as c:
        yield c

    # Restore original path
    database.DB_PATH = original_path


def test_successful_booking(client):
    """POST valid data → 302 redirect to /confirmation/<num>"""
    response = client.post('/book/1', data={
        'passenger_name': 'Alice Smith',
        'passenger_email': 'alice@example.com',
        'num_passengers': '2'
    }, follow_redirects=False)

    assert response.status_code == 302
    location = response.headers.get('Location', '')
    assert '/confirmation/' in location

    # Follow the redirect and check the confirmation page
    conf_response = client.get(location)
    assert conf_response.status_code == 200
    html = conf_response.data.decode()
    assert 'Booking Confirmed' in html
    assert 'Alice Smith' in html
    assert 'alice@example.com' in html
    # Total price for flight 1: $189.99 × 2 = $379.98
    assert '379.98' in html
    # Total carbon: 112.50 × 2 = 225.00
    assert '225.00' in html


def test_validation_errors(client):
    """POST with missing name, bad email, and invalid passenger count → 200 with errors"""
    response = client.post('/book/1', data={
        'passenger_name': '',
        'passenger_email': 'not-an-email',
        'num_passengers': '0'
    })
    assert response.status_code == 200
    html = response.data.decode()
    assert 'Passenger name is required' in html
    assert 'valid email' in html
    assert 'between 1 and 9' in html


def test_exceeds_available_seats(client):
    """POST with num_passengers > available_seats → 200 with seat availability error"""
    # Flight 5 (UA505) has 60 available seats — request 999
    response = client.post('/book/5', data={
        'passenger_name': 'Bob Jones',
        'passenger_email': 'bob@example.com',
        'num_passengers': '999'
    })
    assert response.status_code == 200
    html = response.data.decode()
    assert 'seat' in html.lower()
    assert 'available' in html.lower()
