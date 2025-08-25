# events/views.py
from math import radians, cos, sin, asin, sqrt
from django.conf import settings
from django.db.models import F, FloatField, Value
from django.db.models.functions import ACos, Cos, Radians, Sin
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import viewsets, mixins, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
import stripe

from rest_framework import serializers

from src.services.events.api.utils import build_explore_sections

from ..models import Organizer, Venue, Category, Event, TicketType, EventStatus
from .serializers import CategorySerializer, VenueSerializer, EventSerializer, EventWriteSerializer, TicketTypeSerializer
from ..permissions import IsOrganizer, IsOwnerOrganizer
from ..utils import stripe_init, build_line_items


EARTH_RADIUS_KM = 6371.0

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    # i need to print print("Auth header =>", request.META.get('HTTP_AUTHORIZATION'))
    def list(self, request, *args, **kwargs):
        print("Auth header =>", request.META.get('HTTP_AUTHORIZATION'))
        return super().list(request, *args, **kwargs)

# class VenueViewSet(viewsets.ModelViewSet):
#     queryset = Venue.objects.all()
#     serializer_class = VenueSerializer
#     filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
#     filterset_fields = ["city","country"]
#     search_fields = ["name","address","city","country"]
#     ordering_fields = ["name","city"]
#     permission_classes = [permissions.IsAuthenticatedOrReadOnly]

#     @action(detail=False, methods=["get"], permission_classes=[permissions.IsAuthenticatedOrReadOnly])
#     def near(self, request):
#         """
#         /venues/near/?lat=..&lng=..&radius_km=20
#         Simple Haversine; for scale use PostGIS.
#         """
#         try:
#             lat = float(request.query_params.get("lat"))
#             lng = float(request.query_params.get("lng"))
#         except (TypeError, ValueError):
#             return Response({"detail":"lat/lng required"}, status=400)
#         radius = float(request.query_params.get("radius_km", 20))

#         # naive filter by bounding box first for speed
#         lat_delta = radius / 111.0
#         lng_delta = radius / (111.0 * max(cos(radians(lat)), 0.01))
#         qs = Venue.objects.filter(
#             lat__gte=lat - lat_delta, lat__lte=lat + lat_delta,
#             lng__gte=lng - lng_delta, lng__lte=lng + lng_delta
#         )

#         # annotate distance (Haversine)
#         def haversine(lat1, lon1, lat2, lon2):
#             from math import radians, sin, cos, sqrt, asin
#             dlat = radians(lat2-lat1)
#             dlon = radians(lon2-lon1)
#             a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
#             return 2*EARTH_RADIUS_KM*asin(sqrt(a))

#         # do it in Python for clarity (for Postgres use Funcs instead)
#         data = []
#         for v in qs:
#             if v.lat is None or v.lng is None:
#                 continue
#             d = haversine(lat, lng, float(v.lat), float(v.lng))
#             if d <= radius:
#                 dct = VenueSerializer(v).data
#                 dct["distance_km"] = round(d, 2)
#                 data.append(dct)
#         data.sort(key=lambda x: x["distance_km"])
#         return Response(data)

class EventViewSet(mixins.CreateModelMixin,
                   mixins.RetrieveModelMixin,
                   mixins.UpdateModelMixin,
                   mixins.DestroyModelMixin,
                   mixins.ListModelMixin,
                   viewsets.GenericViewSet):
    queryset = Event.objects.all().select_related("organizer","venue").prefetch_related("ticket_types","categories")
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["type","status","categories","venue__city","venue__country"]
    search_fields = ["title","description","venue__name","venue__city","venue__country"]
    ordering_fields = ["start_at","created_at","title"]
    
    def get_permissions(self):
        if self.action in ["list", "retrieve", "explore"]:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsOrganizer()]

    def get_serializer_class(self):
        return EventWriteSerializer if self.action in ["create","update","partial_update"] else EventSerializer

    def perform_create(self, serializer):
        organizer = self.request.user.organizer_profile
        serializer.save(organizer=organizer)

    @action(detail=False, methods=["get"], permission_classes=[permissions.AllowAny])
    def explore(self, request):
        
        serializer_fn = lambda qs, many=True: self.get_serializer(qs, many=many).data

        sections = build_explore_sections(
            request=request,
            base_qs=self.get_queryset(),    # already select_related/prefetch in your viewset
            serialize=serializer_fn,
            default_limit=8,
            default_soon_days=14,
            # include_sections=["featured","popular","soon","category","near"],  # optional filter
        )
        return Response({"sections": sections})

    def _paginate(self, qs):
        page = self.paginate_queryset(qs)
        ser = self.get_serializer(page or qs, many=True)
        return self.get_paginated_response(ser.data) if page else Response(ser.data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated, IsOrganizer])
    def publish(self, request, pk=None):
        event = self.get_object()
        if not IsOwnerOrganizer().has_object_permission(request, self, event):
            return Response({"detail":"Forbidden"}, status=403)
        event.status = EventStatus.PUBLISHED
        event.published_at = timezone.now()
        event.save(update_fields=["status","published_at"])
        return Response({"status":"ok"})

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated, IsOrganizer])
    def cancel(self, request, pk=None):
        event = self.get_object()
        if not IsOwnerOrganizer().has_object_permission(request, self, event):
            return Response({"detail":"Forbidden"}, status=403)
        event.status = EventStatus.CANCELLED
        event.save(update_fields=["status"])
        return Response({"status":"ok"})

# class TicketTypeViewSet(viewsets.ModelViewSet):
#     queryset = TicketType.objects.all().select_related("event")
#     serializer_class = TicketTypeSerializer
#     filter_backends = [DjangoFilterBackend]
#     filterset_fields = ["event","is_active"]
#     permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    

from django.utils import timezone
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET
from rest_framework import viewsets, mixins, permissions, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response

from ..models import Booking, BookingItem, Ticket, Payment, BookingStatus, PaymentStatus
from .serializers import (
    BookingCreateSerializer, BookingDetailSerializer, TicketSerializer, PaymentSerializer
)

class BookingViewSet(mixins.CreateModelMixin,
                     mixins.ListModelMixin,
                    #  mixins.RetrieveModelMixin,
                     viewsets.GenericViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).select_related("event").prefetch_related("items__ticket_type")

    def get_serializer_class(self):
        if self.action == "create":
            return BookingCreateSerializer
        if self.action in ["list", "retrieve"]:
            return BookingDetailSerializer
        return serializers.Serializer

    @action(detail=True, methods=["get"])
    def tickets(self, request, pk=None):
        booking = self.get_object()
        qs = Ticket.objects.filter(booking_item__booking=booking).select_related("booking_item__ticket_type")
        return Response(TicketSerializer(qs, many=True).data)

    @action(detail=True, methods=["post"])
    def start_payment(self, request, pk=None):
        booking = self.get_object()
        if booking.status != BookingStatus.AWAITING_PAYMENT:
            return Response({"detail":"Booking is not awaiting payment."}, status=400)
        
        if booking.amount_total == 0:
            booking.status = BookingStatus.CONFIRMED
            booking.confirmed_at = timezone.now()
            booking.save(update_fields=["status","confirmed_at"])
            return Response({"status": "confirmed_free", "booking_id": booking.id})
        
        # Create a payment intent with your PSP (stub here)
        payment = Payment.objects.create(
            booking=booking,
            provider="stripe",
            amount=booking.amount_total,
            currency=booking.currency,
            status=PaymentStatus.INITIATED,
        )
        
        stripe = stripe_init()
        
        line_items = build_line_items(booking)

        success_url = settings.FRONTEND_SUCCESS_URL + f"?session_id={{CHECKOUT_SESSION_ID}}&booking_id={{booking.id}}"
        cancel_url  = settings.FRONTEND_CANCEL_URL + f"?booking_id={{booking.id}}"

        session = stripe.checkout.Session.create(
            mode="payment",
            line_items=line_items,
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={"booking_id": str(booking.id), "payment_id": str(payment.id)},
        )

        payment.external_id = session.id
        payment.save(update_fields=["external_id"])
        return Response({"checkout_url": session.url})
    

@require_GET
def success_page(request):
    # Stripe will append the session id if you used {CHECKOUT_SESSION_ID}
    session_id = request.GET.get("session_id")
    booking_id = request.GET.get("booking_id")
    # Optional: call your own /api/payments/verify/?session_id=... from here
    return HttpResponse(f"""
      <h2>✅ Payment Success</h2>
      <p>Booking: {booking_id}</p>
      <p>Session: {session_id}</p>
      <p>You can now hit your verify API from Postman or a browser.</p>
    """)

@require_GET
def cancel_page(request):
    booking_id = request.GET.get("booking_id")
    return HttpResponse(f"""
      <h2>❌ Payment Cancelled</h2>
      <p>Booking: {booking_id}</p>
    """)

@csrf_exempt
@api_view(["POST"])
@permission_classes([])
def payment_webhook(request):
    payload = request.body
    sig = request.META.get("HTTP_STRIPE_SIGNATURE")
    try:
        event = stripe.Webhook.construct_event(
            payload, sig, settings.STRIPE_WEBHOOK_SECRET
        )
    except Exception:
        return Response(status=400)

    if event.get("type") == "checkout.session.completed":
        session = event["data"]["object"]
        session_id = session.get("id")
        meta = session.get("metadata") or {}
        payment_id = meta.get("payment_id")

        if not payment_id or not session_id:
            return Response(status=200)
        try:
            with transaction.atomic():
                payment = (Payment.objects
                           .select_for_update()
                           .select_related("booking")
                           .get(id=payment_id, external_id=session_id))
                if payment.status != PaymentStatus.SUCCEEDED:   
                    payment.status = PaymentStatus.SUCCEEDED
                    if session.get("payment_intent") and not payment.stripe_payment_intent:
                        payment.stripe_payment_intent = session["payment_intent"]
                    payment.save(update_fields=["status","stripe_payment_intent","updated_at"])

                    booking = payment.booking
                    if booking.status != BookingStatus.CONFIRMED:
                        booking.status = BookingStatus.CONFIRMED
                        booking.confirmed_at = timezone.now()
                        booking.save(update_fields=["status","confirmed_at"])
        except Payment.DoesNotExist:
            return Response(status=200)

    return Response(status=200)

# events/views_checkin.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from ..models import Ticket

@api_view(["POST"])
@permission_classes([IsAuthenticated, IsOrganizer])
def checkin(request):
    code = request.data.get("code")
    if not code:
        return Response({"detail":"code required"}, status=400)
    try:
        t = Ticket.objects.select_related("booking_item__booking__event__organizer").get(code=code)
    except Ticket.DoesNotExist:
        return Response({"detail":"Ticket not found"}, status=404)
    # organizer auth (must own the event)
    org = getattr(request.user, "organizer_profile", None)
    if not org or t.booking_item.booking.event.organizer_id != org.id:
        return Response({"detail":"Not your event."}, status=403)
    if t.checked_in_at:
        return Response({"detail":"Already checked in", "checked_in_at": t.checked_in_at})
    t.checked_in_at = timezone.now()
    t.save(update_fields=["checked_in_at"])
    return Response({"detail":"Checked in", "ticket_id": t.id, "checked_in_at": t.checked_in_at})
