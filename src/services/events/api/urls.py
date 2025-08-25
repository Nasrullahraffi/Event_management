# events/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CategoryViewSet, EventViewSet, cancel_page, success_page
from .views import BookingViewSet, payment_webhook
from .views import checkin

router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="categories")
# router.register(r"venues", VenueViewSet, basename="venues")
router.register(r"events", EventViewSet, basename="events")
# router.register(r"ticket-types", TicketTypeViewSet, basename="tickettypes")
router.register(r"bookings", BookingViewSet, basename="bookings")

urlpatterns = [
    path("", include(router.urls)),
    path("payments/webhook/", payment_webhook, name="payments-webhook"),
    
    
    path("payments/success/", success_page, name="payments-success"),
    path("payments/cancel/", cancel_page, name="payments-cancel"),
    
    path("checkin/", checkin, name="checkin"),
]
