"""URL patterns for authentication and events."""
from django.urls import path
from events.views_jwt import CustomTokenObtainPairView
from . import views
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('auth/register/', views.register_view, name='register'),
    path('auth/login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/login/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('events/search/', views.event_search_view, name='event-search'),
    path('events/', views.event_list_create_view, name='event-list-create'),
    path('events/<int:event_id>/', views.event_detail_view, name='event-detail'),
    path('events/<int:event_id>/add-seats/', views.add_seats_view, name='event-add-seats'),
]