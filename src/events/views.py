"""Views for authentication and event management."""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.utils import timezone
from django.shortcuts import get_object_or_404

from .models import Event
from .serializers import RegisterSerializer, EventSerializer


# ──────────────────────────────────────────────
# Auth Views
# ──────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    """Register a new user account."""
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(
            {
                'id': user.id,
                'username': user.username,
                'email': user.email,
            },
            status=status.HTTP_201_CREATED,
        )
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )


# ──────────────────────────────────────────────
# Event Views
# ──────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def event_list_create_view(request):
    """
    GET  /api/events — List all upcoming events.
    POST /api/events — Create a new event (admin only).
    """
    if request.method == 'GET':
        events = Event.objects.filter(
            date_time__gt=timezone.now()
        )
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(events, request)
        serializer = EventSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    # POST — admin only
    if not request.user.is_staff:
        return Response(
            {'detail': 'Only admin users can create events.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    serializer = EventSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def event_detail_view(request, event_id):
    """
    GET    /api/events/:id — View event details.
    PUT    /api/events/:id — Update event (admin only).
    DELETE /api/events/:id — Delete event (admin only).
    """
    event = get_object_or_404(Event, pk=event_id)

    if request.method == 'GET':
        serializer = EventSerializer(event)
        return Response(serializer.data)

    # PUT and DELETE — admin only
    if not request.user.is_staff:
        return Response(
            {'detail': 'Only admin users can modify events.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    if request.method == 'PUT':
        serializer = EventSerializer(event, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    if request.method == 'DELETE':
        event.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def event_search_view(request):
    """
    GET /api/events/search — Search events by filters.

    Query params: name, venue, category, date_from, date_to,
                  min_price, max_price
    """
    queryset = Event.objects.filter(
        date_time__gt=timezone.now()
    )

    name = request.query_params.get('name')
    if name:
        queryset = queryset.filter(name__icontains=name)

    venue = request.query_params.get('venue')
    if venue:
        queryset = queryset.filter(venue__icontains=venue)

    category = request.query_params.get('category')
    if category:
        queryset = queryset.filter(category=category)

    date_from = request.query_params.get('date_from')
    if date_from:
        queryset = queryset.filter(date_time__gte=date_from)

    date_to = request.query_params.get('date_to')
    if date_to:
        queryset = queryset.filter(date_time__lte=date_to)

    min_price = request.query_params.get('min_price')
    if min_price:
        queryset = queryset.filter(
            ticket_price__gte=min_price
        )

    max_price = request.query_params.get('max_price')
    if max_price:
        queryset = queryset.filter(
            ticket_price__lte=max_price
        )

    paginator = PageNumberPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = EventSerializer(page, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_seats_view(request, event_id):
    """
    POST /api/events/:id/add-seats — Add seats (admin only).
    """
    if not request.user.is_staff:
        return Response(
            {'detail': 'Only admin users can add seats.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    event = get_object_or_404(Event, pk=event_id)
    seats = request.data.get('seats')

    if not seats or int(seats) < 1:
        return Response(
            {'detail': 'Seats must be a positive integer.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    event.seats_available += int(seats)
    event.save()

    serializer = EventSerializer(event)
    return Response(serializer.data)