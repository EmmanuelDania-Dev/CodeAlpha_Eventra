
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Event, Registration


User = get_user_model()


class EventRegistrationAuthenticationTests(APITestCase):

    def test_unauthenticated_user_cannot_register(self):
        response = self.client.post(
            "/api/events/1/register/",
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


class EventRegistrationTests(APITestCase):

    def setUp(self):
        self.attendee = User.objects.create_user(
            username="test_attendee",
            email="attendee@example.com",
            password="testpassword123"
        )

        self.event = Event.objects.create(
            title="Django Backend Workshop",
            description="A workshop about Django APIs.",
            location="Benin City",
            start_date=timezone.now() + timedelta(days=1),
            end_date=timezone.now() + timedelta(days=1, hours=3),
            capacity=50,
            organiser=self.attendee
        )

    def test_authenticated_user_can_register(self):
        self.client.force_authenticate(user=self.attendee)

        response = self.client.post(
            f"/api/events/{self.event.id}/register/",
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            Registration.objects.filter(
                attendee=self.attendee,
                event=self.event
            ).exists()
        )

    def test_user_cannot_register_twice(self):
        self.client.force_authenticate(user=self.attendee)

        Registration.objects.create(
            attendee=self.attendee,
            event=self.event
        )

        response = self.client.post(
            f"/api/events/{self.event.id}/register/",
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(
            Registration.objects.filter(
                attendee=self.attendee,
                event=self.event
            ).count(),
            1
        )

    def test_user_cannot_register_when_event_is_full(self):
        self.event.capacity = 1
        self.event.save()

        another_attendee = User.objects.create_user(
            username="another_attendee",
            email="another@example.com",
            password="testpassword123"
        )

        Registration.objects.create(
            attendee=another_attendee,
            event=self.event
        )

        self.client.force_authenticate(user=self.attendee)

        response = self.client.post(
            f"/api/events/{self.event.id}/register/",
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(
            Registration.objects.filter(
                event=self.event,
                status="confirmed"
            ).count(),
            1
        )

    def test_user_can_cancel_registration(self):
        self.client.force_authenticate(user=self.attendee)

        registration = Registration.objects.create(
            attendee=self.attendee,
            event=self.event
        )

        response = self.client.post(
            f"/api/events/registrations/{registration.id}/cancel/",
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        registration.refresh_from_db()

        self.assertEqual(registration.status, "cancelled")

    def test_user_cannot_cancel_another_users_registration(self):
        another_attendee = User.objects.create_user(
            username="another_attendee",
            email="another@example.com",
            password="testpassword123"
        )

        registration = Registration.objects.create(
            attendee=another_attendee,
            event=self.event
        )

        self.client.force_authenticate(user=self.attendee)

        response = self.client.post(
            f"/api/events/registrations/{registration.id}/cancel/",
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        registration.refresh_from_db()

        self.assertEqual(registration.status, "confirmed")

    def test_user_cannot_cancel_registration_twice(self):
        self.client.force_authenticate(user=self.attendee)

        registration = Registration.objects.create(
            attendee=self.attendee,
            event=self.event,
            status="cancelled"
        )

        response = self.client.post(
            f"/api/events/registrations/{registration.id}/cancel/",
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(
            response.data["detail"],
            "This registration has already been cancelled"
        )

    def test_user_can_view_their_registrations(self):
        self.client.force_authenticate(user=self.attendee)

        Registration.objects.create(
            attendee=self.attendee,
            event=self.event
        )

        response = self.client.get(
            "/api/events/my-registrations/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["event"]["title"],
            self.event.title
        )

        self.assertEqual(
            response.data[0]["attendee"]["username"],
            self.attendee.username
        )

    def test_unauthenticated_user_cannot_view_their_registrations(self):
        response = self.client.get(
            "/api/events/my-registrations/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_my_registrations_only_returns_current_users_registrations(self):
        another_attendee = User.objects.create_user(
            username="another_attendee",
            email="another@example.com",
            password="testpassword123"
        )

        Registration.objects.create(
            attendee=self.attendee,
            event=self.event
        )

        Registration.objects.create(
            attendee=another_attendee,
            event=self.event
        )

        self.client.force_authenticate(user=self.attendee)

        response = self.client.get(
            "/api/events/my-registrations/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["attendee"]["username"],
            self.attendee.username
        )

    def test_regular_user_cannot_create_event(self):
        self.client.force_authenticate(user=self.attendee)

        response = self.client.post(
            "/api/events/create/",
            {
                "title": "New Django Workshop",
                "description": "A workshop about Django.",
                "location": "Benin City",
                "start_date": (
                    timezone.now() + timedelta(days=2)
                ).isoformat(),
                "end_date": (
                    timezone.now() + timedelta(days=2, hours=3)
                ).isoformat(),
                "capacity": 30
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_organiser_can_create_event(self):
        organiser = User.objects.create_user(
            username="test_organiser",
            email="organiser@example.com",
            password="testpassword123",
            is_organiser=True
        )

        self.client.force_authenticate(user=organiser)

        response = self.client.post(
            "/api/events/create/",
            {
                "title": "Python API Workshop",
                "description": "Learning to build APIs with Django.",
                "location": "Benin City",
                "start_date": (
                    timezone.now() + timedelta(days=2)
                ).isoformat(),
                "end_date": (
                    timezone.now() + timedelta(days=2, hours=3)
                ).isoformat(),
                "capacity": 30
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertEqual(
            response.data["organiser"],
            organiser.id
        )

        self.assertTrue(
            Event.objects.filter(
                title="Python API Workshop",
                organiser=organiser
            ).exists()
        )

    def test_anyone_can_view_event_list(self):
        response = self.client.get("/api/events/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["title"],
            self.event.title
        )

    def test_anyone_can_view_event_details(self):
        response = self.client.get(
            f"/api/events/{self.event.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["title"],
            self.event.title
        )

    def test_event_detail_returns_404_for_nonexistent_event(self):
        response = self.client.get("/api/events/9999/")

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_event_cannot_end_before_it_starts(self):
        organiser = User.objects.create_user(
            username="date_test_organiser",
            email="date@example.com",
            password="testpassword123",
            is_organiser=True
        )

        self.client.force_authenticate(user=organiser)

        start_date = timezone.now() + timedelta(days=3)
        end_date = timezone.now() + timedelta(days=2)

        response = self.client.post(
            "/api/events/create/",
            {
                "title": "Invalid Date Workshop",
                "description": "Testing event date validation.",
                "location": "Benin City",
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "capacity": 30
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("end_date", response.data)

    def test_event_capacity_must_be_greater_than_zero(self):
        organiser = User.objects.create_user(
            username="capacity_test_organiser",
            email="capacity@example.com",
            password="testpassword123",
            is_organiser=True
        )

        self.client.force_authenticate(user=organiser)

        response = self.client.post(
            "/api/events/create/",
            {
                "title": "Invalid Capacity Workshop",
                "description": "Testing capacity validation.",
                "location": "Benin City",
                "start_date": (
                    timezone.now() + timedelta(days=2)
                ).isoformat(),
                "end_date": (
                    timezone.now() + timedelta(days=2, hours=3)
                ).isoformat(),
                "capacity": 0
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("capacity", response.data)
