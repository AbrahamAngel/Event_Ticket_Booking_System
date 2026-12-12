"""
Tests for user registration and login endpoints.
Written BEFORE implementation following TDD red-green-refactor cycle.
"""

import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status


@pytest.fixture
def api_client():
    """Return an unauthenticated API client."""
    return APIClient()


@pytest.fixture
def create_user():
    """Factory fixture to create a user."""
    def _create_user(username='testuser', email='test@example.com', password='TestPass123!'):
        return User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
    return _create_user


@pytest.mark.django_db
class TestUserRegistration:
    """Tests for POST /api/auth/register"""

    def test_register_user_successfully(self, api_client):
        """A new user can register with valid credentials."""
        payload = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'StrongPass123!',
        }
        response = api_client.post('/api/auth/register', payload, format='json')

        assert response.status_code == status.HTTP_201_CREATED
        assert 'id' in response.data
        assert response.data['username'] == 'newuser'
        assert response.data['email'] == 'newuser@example.com'
        assert 'password' not in response.data  # Password must not be returned

    def test_register_duplicate_username_fails(self, api_client, create_user):
        """Registration with an existing username must be rejected."""
        create_user(username='existinguser')

        payload = {
            'username': 'existinguser',
            'email': 'different@example.com',
            'password': 'StrongPass123!',
        }
        response = api_client.post('/api/auth/register', payload, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_without_password_fails(self, api_client):
        """Registration without a password must be rejected."""
        payload = {
            'username': 'newuser',
            'email': 'newuser@example.com',
        }
        response = api_client.post('/api/auth/register', payload, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_without_email_fails(self, api_client):
        """Registration without an email must be rejected."""
        payload = {
            'username': 'newuser',
            'password': 'StrongPass123!',
        }
        response = api_client.post('/api/auth/register', payload, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestUserLogin:
    """Tests for POST /api/auth/login"""

    def test_login_with_valid_credentials(self, api_client, create_user):
        """A registered user can log in and receive JWT tokens."""
        create_user(username='loginuser', password='TestPass123!')

        payload = {
            'username': 'loginuser',
            'password': 'TestPass123!',
        }
        response = api_client.post('/api/auth/login', payload, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data

    def test_login_with_wrong_password_fails(self, api_client, create_user):
        """Login with incorrect password must be rejected."""
        create_user(username='loginuser', password='TestPass123!')

        payload = {
            'username': 'loginuser',
            'password': 'WrongPassword!',
        }
        response = api_client.post('/api/auth/login', payload, format='json')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_with_nonexistent_user_fails(self, api_client):
        """Login with a username that doesn't exist must be rejected."""
        payload = {
            'username': 'ghostuser',
            'password': 'TestPass123!',
        }
        response = api_client.post('/api/auth/login', payload, format='json')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED