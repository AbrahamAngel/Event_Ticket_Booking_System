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
        username='admin', email='admin@example.com',
        password='AdminPass123!', is_staff=True
    )
    client = APIClient()
    response = client.post('/api/auth/login', {
        'username': 'admin', 'password': 'AdminPass123!'
    }, format='json')
    return user, response.data['access']


@pytest.fixture
def regular_user(db):
    """Create a regular user and return user + JWT token."""
    user =