from rest_framework import serializers
from ..models import Organizer, Venue, Category, Event, EventCategory, TicketType

from decimal import Decimal
from django.db.models import Sum
from django.utils import timezone
from ..models import Event, TicketType, Booking, BookingItem, Ticket, Payment, BookingStatus, PaymentStatus


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]

class VenueSerializer(serializers.ModelSerializer):
    distance_km = serializers.FloatField(read_only=True)  # annotated in near-me
    class Meta:
        model = Venue
        fields = ["id", "name", "address", "city", "country", "lat", "lng", "distance_km"]

class TicketTypeSerializer(serializers.ModelSerializer):
    remaining = serializers.IntegerField(read_only=True)
    class Meta:
        model = TicketType
        fields = ["id","event","name","price","currency","capacity","max_per_user",
                  "sales_start_at","sales_end_at","is_active","remaining"]

class EventSerializer(serializers.ModelSerializer):
    organizer_name = serializers.CharField(source="organizer.org_name", read_only=True)
    categories = CategorySerializer(many=True, read_only=True)
    ticket_types = TicketTypeSerializer(many=True, read_only=True)

    class Meta:
        model = Event
        fields = ["id","title","description","type","status","start_at","end_at","tz",
                  "venue","online_url","cover_image","organizer","organizer_name",
                  "categories","ticket_types","published_at","created_at"]
        read_only_fields = ["organizer","published_at","created_at"]

class EventWriteSerializer(EventSerializer):
    category_ids = serializers.PrimaryKeyRelatedField(
        many=True, write_only=True, queryset=Category.objects.all(), source="categories"
    )
    class Meta(EventSerializer.Meta):
        fields = EventSerializer.Meta.fields + ["category_ids"]
        
        

class BookingItemInput(serializers.Serializer):
    ticket_type = serializers.PrimaryKeyRelatedField(queryset=TicketType.objects.all())
    quantity = serializers.IntegerField(min_value=1)

class BookingCreateSerializer(serializers.ModelSerializer):
    items = BookingItemInput(many=True, write_only=True)
    class Meta:
        model = Booking
        fields = ["id","event","amount_total","currency","status","items","created_at","confirmed_at"]
        read_only_fields = ["amount_total","currency","status","created_at","confirmed_at"]

    def validate(self, attrs):
        event = attrs["event"]
        if not event.is_active_sales:
            raise serializers.ValidationError("Sales are closed for this event.")
        return attrs

    def create(self, validated):
        user = self.context["request"].user
        items = validated.pop("items")
        booking = Booking.objects.create(user=user, **validated)

        total = Decimal("0.00")
        currency = None

        for it in items:
            tt = it["ticket_type"]
            qty = it["quantity"]

            # per-user limit based on CONFIRMED bookings
            already = (BookingItem.objects
                       .filter(ticket_type=tt, booking__user=user, booking__status=BookingStatus.CONFIRMED)
                       .aggregate(n=Sum("quantity"))["n"] or 0)
            if qty + already > tt.max_per_user:
                raise serializers.ValidationError(f"Per-user limit exceeded for {tt.name}.")

            # capacity remaining based on CONFIRMED bookings
            sold = (BookingItem.objects
                     .filter(ticket_type=tt, booking__status=BookingStatus.CONFIRMED)
                     .aggregate(n=Sum("quantity"))["n"] or 0)
            remaining = max(tt.capacity - (sold or 0), 0)
            if qty > remaining:
                raise serializers.ValidationError(f"Only {remaining} left for {tt.name}.")

            BookingItem.objects.create(booking=booking, ticket_type=tt, quantity=qty, unit_price=tt.price)
            total += tt.price * qty
            currency = currency or tt.currency

        booking.amount_total = total
        booking.currency = currency or "PKR"
        booking.status = BookingStatus.CONFIRMED if total == 0 else BookingStatus.AWAITING_PAYMENT
        if booking.status == BookingStatus.CONFIRMED:
            booking.confirmed_at = timezone.now()
        booking.save(update_fields=["amount_total","currency","status","confirmed_at"])
        return booking

class BookingItemOut(serializers.Serializer):
    ticket_type = serializers.IntegerField()
    name = serializers.CharField()
    quantity = serializers.IntegerField()
    unit_price = serializers.CharField()

class BookingDetailSerializer(serializers.ModelSerializer):
    items = serializers.SerializerMethodField()
    class Meta:
        model = Booking
        fields = ["id","event","amount_total","currency","status","created_at","confirmed_at","items"]
    def get_items(self, obj):
        return [{
            "ticket_type": bi.ticket_type.id,
            "name": bi.ticket_type.name,
            "quantity": bi.quantity,
            "unit_price": str(bi.unit_price)
        } for bi in obj.items.select_related("ticket_type")]

class TicketSerializer(serializers.ModelSerializer):
    ticket_type_name = serializers.CharField(
        source="booking_item.ticket_type.name", read_only=True
    )
    class Meta:
        model = Ticket
        fields = ["id","code","ticket_type_name","owner_name","owner_email","qr_image","issued_at","checked_in_at"]

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["id","provider","status","amount","currency","external_id","created_at","updated_at"]