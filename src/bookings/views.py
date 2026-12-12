"""Views for booking management."""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.db import transaction

from events.models import Event
from .models import Booking
from .serializers import BookingSerializer


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def book_tickets_view(request, event_id):
    """
    POST /api/events/:id/book — Book tickets for an event.

    Request body: { "tickets": 2 }
    Business rules:
    - Tickets must be >= 1 and <= seats_available
    - Event must not have started
    - Seats available decrease by ticket count
    - Total price = ticket_price * num_tickets
    """
    event = get_object_or_404(Event, pk=event_id)

    # Check event hasn't started
    if event.date_time <= timezone.now():
        return Response(
            {'detail': 'Cannot book a past or ongoing event.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Validate ticket count
    tickets = request.data.get('tickets')
    if tickets is None:
        return Response(
            {'detail': 'Number of tickets is required.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        tickets = int(tickets)
    except (ValueError, TypeError):
        return Response(
            {'detail': 'Tickets must be a whole number.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if tickets < 1:
        return Response(
            {'detail': 'Must book at least 1 ticket.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if tickets > event.seats_available:
        return Response(
            {
                'detail': (
                    f'Only {event.seats_available} seats '
                    f'available.'
                )
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Create booking atomically
    with transaction.atomic():
        total_price = event.ticket_price * tickets
        booking = Booking.objects.create(
            user=request.user,
            event=event,
            num_tickets=tickets,
            total_price=total_price,
            status='confirmed',
        )
        event.seats_available -= tickets
        event.save()

    serializer = BookingSerializer(booking)
    return Response(
        serializer.data,
        status=status.HTTP_201_CREATED,
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_booking_view(request, booking_id):
    """
    POST /api/bookings/:id/cancel — Cancel a booking.

    Business rules:
    - Only the booking owner can cancel
    - Cannot cancel twice
    - Cannot cancel after event has started
    - Cancellation restores seats
    """
    booking = get_object_or_404(Booking, pk=booking_id)

    # Only the owner can cancel
    if booking.user != request.user:
        return Response(
            {'detail': 'You can only cancel your own bookings.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    # Cannot cancel twice
    if booking.status == 'cancelled':
        return Response(
            {'detail': 'This booking is already cancelled.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Cannot cancel after event started
    if booking.event.date_time <= timezone.now():
        return Response(
            {'detail': 'Cannot cancel after event has started.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Cancel and restore seats
    with transaction.atomic():
        booking.status = 'cancelled'
        booking.save()
        booking.event.seats_available += booking.num_tickets
        booking.event.save()

    serializer = BookingSerializer(booking)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_bookings_view(request):
    """
    GET /api/bookings/me — View logged-in user's bookings.
    """
    bookings = Booking.objects.filter(user=request.user)
    paginator = PageNumberPagination()
    page = paginator.paginate_queryset(bookings, request)
    serializer = BookingSerializer(page, many=True)
    return paginator.get_paginated_response(serializer.data)