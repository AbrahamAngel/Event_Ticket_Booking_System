"""URL patterns for the bookings app."""

from django.urls import path
from . import views

urlpatterns = [
    path(
        'events/<int:event_id>/book',
        views.book_tickets_view,
        name='book-tickets',
    ),
    path(
        'bookings/me',
        views.my_bookings_view,
        name='my-bookings',
    ),
    path(
        'bookings/<int:booking_id>/cancel',
        views.cancel_booking_view,
        name='cancel-booking',
    ),
]