from rest_framework import serializers
from django.contrib.auth import get_user_model

from .models import Event, Registration


User = get_user_model()


class EventSerializer(serializers.ModelSerializer):

    class Meta:
        model = Event
        fields = "__all__"
        read_only_fields = ("organiser", "created_at", "updated_at")

    def validate_capacity(self, value):
        if value < 1:
            raise serializers.ValidationError(
                "Event capacity must be at least 1."
            )

        return value

    def validate(self, attrs):
        start_date = attrs.get(
            "start_date",
            getattr(self.instance, "start_date", None)
        )

        end_date = attrs.get(
            "end_date",
            getattr(self.instance, "end_date", None)
        )

        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError({
                "end_date": "Event end date must be later than start date."
            })

        return attrs


class RegistrationEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = (
            "id",
            "title",
            "description",
            "location",
            "start_date",
            "end_date",

        )

class RegistrationAttendeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
        )

class RegistrationSerializer(serializers.ModelSerializer):
    event = RegistrationEventSerializer(read_only=True)
    attendee = RegistrationAttendeeSerializer(read_only=True)

    class Meta:
        model = Registration
        fields = "__all__"
        read_only_fields = (
            "id",
            "attendee",
            "event",
            "registered_at",
            "status",
        )