from django.contrib import admin

from .models import Event, Registration


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "organiser",
        "location",
        "start_date",
        "capacity",
        "registration_count",
    )

    list_filter = ("start_date", "created_at")
    search_fields = ("title", "location", "organiser__username")
    ordering = ("start_date",)


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = (
        "attendee",
        "event",
        "status",
        "registered_at",
    )

    list_filter = ("status", "registered_at")
    search_fields = ("attendee__username", "event__title")