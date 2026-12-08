from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from django.db.models import QuerySet
from rest_framework.views import APIView

from .models import Event, Registration
from .serializers import EventSerializer, RegistrationSerializer
from .permissions import IsOrganiser

class EventListView(generics.ListAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [AllowAny]

class EventDetailView(generics.RetrieveAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [AllowAny]

class EventCreateView(generics.CreateAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsOrganiser]

    def perform_create(self, serializer):
        serializer.save(organiser=self.request.user)

class EventRegistrationView(generics.CreateAPIView):
    queryset = Registration.objects.all()
    serializer_class = RegistrationSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        event = get_object_or_404(
            Event,
            pk=self.kwargs["event_id"]
        )

        attendee = self.request.user

        already_registered = Registration.objects.filter(
            event=event,
            attendee=attendee
        ).exists()

        if already_registered:
            raise ValidationError(
                "You have already registered for this event."
            )

        if event.registration_count >= event.capacity:
            raise ValidationError(
                "Sorry, this event is fully booked."
            )

        serializer.save(
            attendee=attendee,
            event=event
        )

class CancelRegistrationView(generics.GenericAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        registration = get_object_or_404(
            Registration,
            pk=self.kwargs["pk"],
            attendee=request.user
        )

        if registration.status == "cancelled":
            return Response(
                {"detail": "This registration has already been cancelled"},
                status=status.HTTP_400_BAD_REQUEST
            )

        registration.status = "cancelled"
        registration.save(update_fields=["status"])

        return Response(
            self.get_serializer(registration).data,
            status=status.HTTP_200_OK
        )

class MyRegistrationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        registrations = Registration.objects.filter(
            attendee=request.user
        ).select_related(
            "event",
            "attendee"
        )

        serializer = RegistrationSerializer(
            registrations,
            many=True
        )

        return Response(serializer.data)
