
from django.db import models
from django.db.models import Q
from django.conf import settings


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=255)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    capacity = models.PositiveIntegerField()

    organiser = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="organised_events"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__gt=models.F("start_date")),
                name="event_end_after_start"
            ),
            models.CheckConstraint(
                condition=Q(capacity__gt=0),
                name="event_capacity_positive"
            ),
        ]

    def __str__(self):
        return self.title

    @property
    def registration_count(self):
        return self.registrations.filter(
            status="confirmed"
        ).count()


class Registration(models.Model):

    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    attendee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="registrations"
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="registrations"
    )

    registered_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.CONFIRMED
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attendee", "event"],
                name="unique_attendee_event"
            ),
            models.CheckConstraint(
                condition=Q(status__in=["confirmed", "cancelled"]),
                name="valid_registration_status"
            ),
        ]

    def __str__(self):
        return f"{self.attendee.username} - {self.event.title}"
