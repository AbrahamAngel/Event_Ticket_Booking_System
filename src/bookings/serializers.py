"""Serializers for the bookings app."""

from rest_framework import serializers
from .models import Booking


class BookingSerializer(serializers.ModelSerializer):
    """Serializer for Booking model."""

    event_name = serializers.CharField(
        source='event.name',
        read_only=True,
    )
    event_code = serializers.CharField(
        source='event.event_code',
        read_only=True,
    )
    event_date = serializers.DateTimeField(
        source='event.date_time',
        read_only=True,
    )

    class Meta:
        model = Booking
        fields = (
            'id',
            'event',
            'event_name',
            'event_code',
            'event_date',
            'num_tickets',
            'total_price',
            'booking_date',
            'status',
        )
        read_only_fields = (
            'id',
            'event',
            'total_price',
            'booking_date',
            'status',
        )