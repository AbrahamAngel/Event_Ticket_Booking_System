"""URL patterns for authentication and events."""

from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView

from . import views

urlpatterns = [
    # Auth
    path('auth/register', views.register_view, name='register'),
    path('auth/login', TokenObtainPairView.as_view(), name='login'),

    # Events
    path('events', views.event_list_create_view, name='event-list-create'),
    path('events/<int:event_id>', views.event_detail_view, name='event-detail'),
]