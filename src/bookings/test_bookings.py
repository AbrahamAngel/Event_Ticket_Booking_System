"""
Tests for Booking endpoints.
Written BEFORE implementation following TDD red-green-refactor cycle.
"""

import pytest
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_client(db):
    """Return an authenticated admin API client."""
    User.objects.create_user(
        username='admin',
        email='admin@example.com',
        password='AdminPass123!',
        is_staff=True,
    )
    client = APIClient()
    resp = client.post(
        '/api/auth/login',
        {'username': 'admin', 'password': 'AdminPass123!'},
        format='json',
    )
    client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {resp.data["access"]}'
    )
    return client


@pytest.fixture
def user_client(db):
    """Return an authenticated regular user client."""
    User.objects.create_user(
        username='user1',
        email='user1@example.com',
        password='UserPass123!',
    )
    client = APIClient()
    resp = client.post(
        '/api/auth/login',
        {'username': 'user1', 'password': 'UserPass123!'},
        format='json',
    )
    client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {resp.data["access"]}'
    )
    return client


@pytest.fixture
def user2_client(db):
    """Return a second authenticated user client."""
    User.objects.create_user(
        username='user2',
        email='user2@example.com',
        password='UserPass123!',
    )
    client = APIClient()
    resp = client.post(
        '/api/auth/login',
        {'username': 'user2', 'password': 'UserPass123!'},
        format='json',
    )
    client.credentials(
        HTTP_AUTHORIZATION=f'Bearer {resp.data["access"]}'
    )
    return client


@pytest.fixture
def future_event(admin_client):
    """Create a future event and return its data."""
    future = timezone.now() + timedelta(days=30)
    data = {
        'event_code': 'EVT001',
        'name': 'Test Concert',
        'venue': 'Test Arena',
        'category': 'concert',
        'date_time': future.isoformat(),
        'ticket_price': '1000.00',
        'seats_available': 10,
    }
    resp = admin_client.post('/api/events', data, format='json')
    return resp.data


@pytest.mark.django_db
class TestBookTickets:
    """Tests for POST /api/events/:id/book"""

    def test_book_tickets_successfully(
        self, user_client, future_event
    ):
        event_id = future_event['id']
        resp = user_client.post(
            f'/api/events/{event_id}/book',
            {'tickets': 2},
            format='json',
        )
        assert resp.status_code == status.HTTP_201_CREATED
        assert resp.data['num_tickets'] == 2
        assert resp.data['total_price'] == '2000.00'
        assert resp.data['status'] == 'confirmed'

    def test_booking_decreases_seats(
        self, user_client, admin_client, future_event
    ):
        event_id = future_event['id']
        user_client.post(
            f'/api/events/{event_id}/book',
            {'tickets': 3},
            format='json',
        )
        resp = admin_client.get(
            f'/api/events/{event_id}',
            format='json',
        )
        assert resp.data['seats_available'] == 7

    def test_cannot_book_more_than_available(
        self, user_client, future_event
    ):
        event_id = future_event['id']
        resp = user_client.post(
            f'/api/events/{event_id}/book',
            {'tickets': 11},
            format='json',
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_cannot_book_zero_tickets(
        self, user_client, future_event
    ):
        event_id = future_event['id']
        resp = user_client.post(
            f'/api/events/{event_id}/book',
            {'tickets': 0},
            format='json',
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_cannot_book_negative_tickets(
        self, user_client, future_event
    ):
        event_id = future_event['id']
        resp = user_client.post(
            f'/api/events/{event_id}/book',
            {'tickets': -1},
            format='json',
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_cannot_book_past_event(self, admin_client, user_client):
        past = timezone.now() - timedelta(days=1)
        from events.models import Event
        event = Event.objects.create(
            event_code='PAST01',
            name='Past Event',
            venue='Old Hall',
            category='concert',
            date_time=past,
            ticket_price=500,
            seats_available=100,
        )
        resp = user_client.post(
            f'/api/events/{event.id}/book',
            {'tickets': 1},
            format='json',
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_unauthenticated_cannot_book(
        self, api_client, future_event
    ):
        event_id = future_event['id']
        resp = api_client.post(
            f'/api/events/{event_id}/book',
            {'tickets': 1},
            format='json',
        )
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestCancelBooking:
    """Tests for POST /api/bookings/:id/cancel"""

    def test_cancel_booking_successfully(
        self, user_client, future_event
    ):
        event_id = future_event['id']
        book_resp = user_client.post(
            f'/api/events/{event_id}/book',
            {'tickets': 2},
            format='json',
        )
        booking_id = book_resp.data['id']
        resp = user_client.post(
            f'/api/bookings/{booking_id}/cancel',
            format='json',
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data['status'] == 'cancelled'

    def test_cancel_restores_seats(
        self, user_client, admin_client, future_event
    ):
        event_id = future_event['id']
        book_resp = user_client.post(
            f'/api/events/{event_id}/book',
            {'tickets': 3},
            format='json',
        )
        booking_id = book_resp.data['id']
        user_client.post(
            f'/api/bookings/{booking_id}/cancel',
            format='json',
        )
        resp = admin_client.get(
            f'/api/events/{event_id}',
            format='json',
        )
        assert resp.data['seats_available'] == 10

    def test_cannot_cancel_other_users_booking(
        self, user_client, user2_client, future_event
    ):
        event_id = future_event['id']
        book_resp = user_client.post(
            f'/api/events/{event_id}/book',
            {'tickets': 1},
            format='json',
        )
        booking_id = book_resp.data['id']
        resp = user2_client.post(
            f'/api/bookings/{booking_id}/cancel',
            format='json',
        )
        assert resp.status_code == status.HTTP_403_FORBIDDEN

    def test_cannot_cancel_twice(
        self, user_client, future_event
    ):
        event_id = future_event['id']
        book_resp = user_client.post(
            f'/api/events/{event_id}/book',
            {'tickets': 1},
            format='json',
        )
        booking_id = book_resp.data['id']
        user_client.post(
            f'/api/bookings/{booking_id}/cancel',
            format='json',
        )
        resp = user_client.post(
            f'/api/bookings/{booking_id}/cancel',
            format='json',
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestMyBookings:
    """Tests for GET /api/bookings/me"""

    def test_view_my_bookings(
        self, user_client, future_event
    ):
        event_id = future_event['id']
        user_client.post(
            f'/api/events/{event_id}/book',
            {'tickets': 2},
            format='json',
        )
        resp = user_client.get('/api/bookings/me', format='json')
        assert resp.status_code == status.HTTP_200_OK
        assert len(resp.data['results']) == 1
        assert resp.data['results'][0]['num_tickets'] == 2

    def test_cannot_see_other_users_bookings(
        self, user_client, user2_client, future_event
    ):
        event_id = future_event['id']
        user_client.post(
            f'/api/events/{event_id}/book',
            {'tickets': 1},
            format='json',
        )
        resp = user2_client.get('/api/bookings/me', format='json')
        assert resp.status_code == status.HTTP_200_OK
        assert len(resp.data['results']) == 0


@pytest.mark.django_db
class TestAddSeats:
    """Tests for POST /api/events/:id/add-seats"""

    def test_admin_can_add_seats(
        self, admin_client, future_event
    ):
        event_id = future_event['id']
        resp = admin_client.post(
            f'/api/events/{event_id}/add-seats',
            {'seats': 50},
            format='json',
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data['seats_available'] == 60

    def test_regular_user_cannot_add_seats(
        self, user_client, future_event
    ):
        event_id = future_event['id']
        resp = user_client.post(
            f'/api/events/{event_id}/add-seats',
            {'seats': 50},
            format='json',
        )
        assert resp.status_code == status.HTTP_403_FORBIDDEN
