from django.urls import path
from .views import (
    EventListView, 
    EventDetailView,
    EventCreateView,
    EventRegistrationView,
    CancelRegistrationView,
    MyRegistrationsView
)

urlpatterns = [
    path("", EventListView.as_view(), name="event-list"),
    path("create/", EventCreateView.as_view(), name="event-create"),
    path("<int:pk>/", EventDetailView.as_view(), name="event-detail"),
    path("<int:event_id>/register/", EventRegistrationView.as_view(), name="event-register"),
    path("registrations/<int:pk>/cancel/", CancelRegistrationView.as_view(), name="registration-cancel"),
    path("my-registrations/", MyRegistrationsView.as_view(), name="my-registrations")
]