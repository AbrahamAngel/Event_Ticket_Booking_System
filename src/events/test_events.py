"""
Tests for Event model and CRUD endpoints.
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
def admin_user(db):
    """Create an admin (staff) user and return user + JWT token."""
    user = User.objects.create_user(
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
    return user, resp.data['access']


@pytest.fixture
def regular_user(db):
    """Create a regular user and return user + JWT token."""
    user = User.objects.create_user(
        username='regular',
        email='regular@example.com',
        password='UserPass123!',
    )
    client = APIClient()
    resp = client.post(
        '/api/auth/login',
        {'username': 'regular', 'password': 'UserPass123!'},
        format='json',
    )
    return user, resp.data['access']


@pytest.fixture
def sample_event_data():
    """Return valid event payload."""
    future = timezone.now() + timedelta(days=30)
    return {
        'event_code': 'EVT001',
        'name': 'Django Conference 2027',
        'venue': 'Bangalore International Centre',
        'category': 'conference',
        'date_time': future.isoformat(),
        'ticket_price': '1500.00',
        'seats_available': 100,
    }


@pytest.mark.django_db
class TestCreateEvent:
    """Tests for POST /api/events"""

    def test_admin_can_create_event(
        self, api_client, admin_user, sample_event_data
    ):
        _, token = admin_user
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        response = api_client.post(
            '/api/events', sample_event_data, format='json'
        )
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['event_code'] == 'EVT001'
        assert response.data['name'] == 'Django Conference 2027'

    def test_regular_user_cannot_create_event(
        self, api_client, regular_user, sample_event_data
    ):
        _, token = regular_user
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        response = api_client.post(
            '/api/events', sample_event_data, format='json'
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_unauthenticated_cannot_create_event(
        self, api_client, sample_event_data
    ):
        response = api_client.post(
            '/api/events', sample_event_data, format='json'
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_duplicate_event_code_rejected(
        self, api_client, admin_user, sample_event_data
    ):
        _, token = admin_user
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        api_client.post(
            '/api/events', sample_event_data, format='json'
        )
        response = api_client.post(
            '/api/events', sample_event_data, format='json'
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestListEvents:
    """Tests for GET /api/events"""

    def test_list_upcoming_events(
        self, api_client, admin_user, sample_event_data
    ):
        _, token = admin_user
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        api_client.post(
            '/api/events', sample_event_data, format='json'
        )
        response = api_client.get('/api/events', format='json')
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) >= 1

    def test_past_events_not_in_list(self, api_client, admin_user):
        _, token = admin_user
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        past = timezone.now() - timedelta(days=1)
        past_event = {
            'event_code': 'PAST001',
            'name': 'Old Event',
            'venue': 'Old Hall',
            'category': 'conference',
            'date_time': past.isoformat(),
            'ticket_price': '500.00',
            'seats_available': 50,
        }
        api_client.post(
            '/api/events', past_event, format='json'
        )
        response = api_client.get('/api/events', format='json')
        codes = [e['event_code'] for e in response.data['results']]
        assert 'PAST001' not in codes


@pytest.mark.django_db
class TestUpdateEvent:
    """Tests for PUT /api/events/:id"""

    def test_admin_can_update_event(
        self, api_client, admin_user, sample_event_data
    ):
        _, token = admin_user
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        create_resp = api_client.post(
            '/api/events', sample_event_data, format='json'
        )
        event_id = create_resp.data['id']
        updated = sample_event_data.copy()
        updated['name'] = 'Updated Conference Name'
        response = api_client.put(
            f'/api/events/{event_id}', updated, format='json'
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'Updated Conference Name'

    def test_regular_user_cannot_update_event(
        self, api_client, admin_user, regular_user, sample_event_data
    ):
        _, admin_token = admin_user
        _, user_token = regular_user
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {admin_token}'
        )
        create_resp = api_client.post(
            '/api/events', sample_event_data, format='json'
        )
        event_id = create_resp.data['id']
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {user_token}'
        )
        updated = sample_event_data.copy()
        updated['name'] = 'Hacked Name'
        response = api_client.put(
            f'/api/events/{event_id}', updated, format='json'
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_update_duplicate_code_rejected(
        self, api_client, admin_user, sample_event_data
    ):
        _, token = admin_user
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        api_client.post(
            '/api/events', sample_event_data, format='json'
        )
        second = sample_event_data.copy()
        second['event_code'] = 'EVT002'
        create_resp = api_client.post(
            '/api/events', second, format='json'
        )
        event_id = create_resp.data['id']
        second['event_code'] = 'EVT001'
        response = api_client.put(
            f'/api/events/{event_id}', second, format='json'
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestDeleteEvent:
    """Tests for DELETE /api/events/:id"""

    def test_admin_can_delete_event(
        self, api_client, admin_user, sample_event_data
    ):
        _, token = admin_user
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        create_resp = api_client.post(
            '/api/events', sample_event_data, format='json'
        )
        event_id = create_resp.data['id']
        response = api_client.delete(f'/api/events/{event_id}')
        assert response.status_code == status.HTTP_204_NO_CONTENT

    def test_regular_user_cannot_delete_event(
        self, api_client, admin_user, regular_user, sample_event_data
    ):
        _, admin_token = admin_user
        _, user_token = regular_user
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {admin_token}'
        )
        create_resp = api_client.post(
            '/api/events', sample_event_data, format='json'
        )
        event_id = create_resp.data['id']
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {user_token}'
        )
        response = api_client.delete(f'/api/events/{event_id}')
        assert response.status_code == status.HTTP_403_FORBIDDEN