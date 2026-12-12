"""Models for the bookings app."""

from django.db import models
from django.contrib.auth.models import User
from events.models import Event


class Booking(models.Model):
    """Represents a ticket booking for an event."""

    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    num_tickets = models.PositiveIntegerField()
    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )
    booking_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='confirmed',
    )

    class Meta:
        ordering = ['-booking_date']

    def __str__(self):
        return (
            f"Booking #{self.id} - {self.user.username} "
            f"- {self.event.name}"
        )