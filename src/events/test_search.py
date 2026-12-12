"""
Tests for event search endpoint.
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
def seed_events(admin_client):
    """Create a variety of events for search testing."""
    future = timezone.now() + timedelta(days=30)
    future2 = timezone.now() + timedelta(days=60)

    events = [
        {
            'event_code': 'CONC01',
            'name': 'Rock Night Live',
            'venue': 'Phoenix Arena',
            'category': 'concert',
            'date_time': future.isoformat(),
            'ticket_price': '2000.00',
            'seats_available': 500,
        },
        {
            'event_code': 'CONF01',
            'name': 'Django Conference 2027',
            'venue': 'Bangalore Convention Centre',
            'category': 'conference',
            'date_time': future.isoformat(),
            'ticket_price': '1500.00',
            'seats_available': 200,
        },
        {
            'event_code': 'SPRT01',
            'name': 'IPL Final 2027',
            'venue': 'Wankhede Stadium',
            'category': 'sports',
            'date_time': future2.isoformat(),
            'ticket_price': '5000.00',
            'seats_available': 30000,
        },
        {
            'event_code': 'THTR01',
            'name': 'Hamlet - Shakespeare',
            'venue': 'Phoenix Arena',
            'category': 'theatre',
            'date_time': future2.isoformat(),
            'ticket_price': '800.00',
            'seats_available': 150,
        },
    ]
    for ev in events:
        admin_client.post('/api/events', ev, format='json')


@pytest.mark.django_db
class TestEventSearch:
    """Tests for GET /api/events/search"""

    def test_search_by_name(self, admin_client, seed_events):
        resp = admin_client.get(
            '/api/events/search',
            {'name': 'Django'},
            format='json',
        )
        assert resp.status_code == status.HTTP_200_OK
        names = [e['name'] for e in resp.data['results']]
        assert 'Django Conference 2027' in names
        assert 'Rock Night Live' not in names

    def test_search_by_venue(self, admin_client, seed_events):
        resp = admin_client.get(
            '/api/events/search',
            {'venue': 'Phoenix'},
            format='json',
        )
        assert resp.status_code == status.HTTP_200_OK
        codes = [e['event_code'] for e in resp.data['results']]
        assert 'CONC01' in codes
        assert 'THTR01' in codes
        assert 'CONF01' not in codes

    def test_search_by_category(self, admin_client, seed_events):
        resp = admin_client.get(
            '/api/events/search',
            {'category': 'sports'},
            format='json',
        )
        assert resp.status_code == status.HTTP_200_OK
        results = resp.data['results']
        assert len(results) == 1
        assert results[0]['event_code'] == 'SPRT01'

    def test_search_by_price_range(self, admin_client, seed_events):
        resp = admin_client.get(
            '/api/events/search',
            {'min_price': '1000', 'max_price': '2000'},
            format='json',
        )
        assert resp.status_code == status.HTTP_200_OK
        codes = [e['event_code'] for e in resp.data['results']]
        assert 'CONC01' in codes
        assert 'CONF01' in codes
        assert 'SPRT01' not in codes
        assert 'THTR01' not in codes

    def test_search_by_date_range(self, admin_client, seed_events):
        start = (timezone.now() + timedelta(days=25)).isoformat()
        end = (timezone.now() + timedelta(days=35)).isoformat()
        resp = admin_client.get(
            '/api/events/search',
            {'date_from': start, 'date_to': end},
            format='json',
        )
        assert resp.status_code == status.HTTP_200_OK
        codes = [e['event_code'] for e in resp.data['results']]
        assert 'CONC01' in codes
        assert 'CONF01' in codes
        assert 'SPRT01' not in codes

    def test_search_no_results(self, admin_client, seed_events):
        resp = admin_client.get(
            '/api/events/search',
            {'name': 'Nonexistent Event XYZ'},
            format='json',
        )
        assert resp.status_code == status.HTTP_200_OK
        assert len(resp.data['results']) == 0
