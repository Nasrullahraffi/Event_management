# events/models.py
import uuid
from decimal import Decimal
from django.conf import settings
from django.db import models
from django.utils import timezone
from src.services.accounts.models import User, UserType
# --- Organizer & Taxonomy ---

class Organizer(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="organizer_profile")
    org_name = models.CharField(max_length=160, blank=True, null=True)
    support_email = models.EmailField(blank=True)
    def __str__(self): return self.org_name

class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=80, unique=True)
    image = models.ImageField(upload_to='category_images/')
    def __str__(self): return self.name

# --- Venues & Events ---

class Venue(models.Model):
    """
    Normalize physical locations and enable near-me by storing lat/lng.
    """
    name = models.CharField(max_length=160)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=80, blank=True)
    country = models.CharField(max_length=80, blank=True)
    lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["city", "country"])]

    def __str__(self):
        return self.name

class EventType(models.TextChoices):
    IN_PERSON = "IN_PERSON", "In-person"
    ONLINE    = "ONLINE", "Online"
    HYBRID    = "HYBRID", "Hybrid"

class EventStatus(models.TextChoices):
    DRAFT     = "DRAFT", "Draft"
    PUBLISHED = "PUBLISHED", "Published"
    CANCELLED = "CANCELLED", "Cancelled"
    ENDED     = "ENDED", "Ended"

class Event(models.Model):
    organizer = models.ForeignKey(Organizer, on_delete=models.CASCADE, related_name="events")
    title = models.CharField(max_length=180)
    description = models.TextField()
    type = models.CharField(max_length=12, choices=EventType.choices)
    status = models.CharField(max_length=12, choices=EventStatus.choices, default=EventStatus.DRAFT)

    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    tz = models.CharField(max_length=64, default="Asia/Karachi")

    # physical
    venue = models.ForeignKey(Venue, on_delete=models.SET_NULL, null=True, blank=True, related_name="events")

    # online
    online_url = models.URLField(blank=True)

    cover_image = models.ImageField(upload_to="event_covers/", blank=True)
    categories = models.ManyToManyField(Category, through="EventCategory", blank=True)

    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["status", "start_at"]),
        ]

    def __str__(self): return self.title

    @property
    def is_active_sales(self):
        return self.status == EventStatus.PUBLISHED and self.start_at > timezone.now()

class EventCategory(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    class Meta:
        unique_together = ("event", "category")

# --- Tickets & Booking ---
TICKET_TYPE_CHOICES = (
    ('VIP', 'Vip'),
    ('PREMIUM', 'Premium'),
    ('REGULAR', 'Regular'),
    ('FREE', 'Free'),
)
class TicketType(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="ticket_types")
    name = models.CharField(max_length=120)
    type = models.CharField(choices=TICKET_TYPE_CHOICES, default='FREE')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="PKR")
    capacity = models.PositiveIntegerField()
    max_per_user = models.PositiveIntegerField(default=10)
    sales_start_at = models.DateTimeField()
    sales_end_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)


    class Meta:
        unique_together = ("event", "name")

        constraints = [
            models.UniqueConstraint(fields=["event", "type"], name="unique_ticket_type_per_event")
        ]


    def __str__(self):
        return f"{self.event} - {self.name}"

# class Event_Coordinators(models.Model):
#     name = models.CharField(max_length=255, blank=True, null=True)
#     user = models.ForeignKey(User, on_delete=models.CASCADE)
class BookingStatus(models.TextChoices):
    PENDING          = "PENDING", "Pending"
    AWAITING_PAYMENT = "AWAITING_PAYMENT", "Awaiting Payment"
    CONFIRMED        = "CONFIRMED", "Confirmed"
    CANCELLED        = "CANCELLED", "Cancelled"
    REFUNDED         = "REFUNDED", "Refunded"

class Booking(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings")
    event = models.ForeignKey(Event, on_delete=models.PROTECT, related_name="bookings")
    amount_total = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    currency = models.CharField(max_length=3, default="PKR")
    status = models.CharField(max_length=18, choices=BookingStatus.choices, default=BookingStatus.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["user", "created_at"]),
            models.Index(fields=["status", "created_at"]),
        ]
        
    def __str__(self):
        # apply truncate for self.event - event return its title
        return f"{self.id}: {self.user} - {(self.event.title[:5] + '...') if len(self.event.title) > 5 else self.event.title}"

class BookingItem(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="items")
    ticket_type = models.ForeignKey(TicketType, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    
    def __str__(self):
        return f"{self.ticket_type.name} for {self.booking.user}"

class Ticket(models.Model):
    booking_item = models.ForeignKey(BookingItem, on_delete=models.CASCADE, related_name="tickets")
    code = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    owner_name = models.CharField(max_length=120)
    owner_email = models.EmailField()
    qr_image = models.ImageField(upload_to="tickets/", blank=True, null=True)
    issued_at = models.DateTimeField(auto_now_add=True)
    checked_in_at = models.DateTimeField(null=True, blank=True)

class PaymentStatus(models.TextChoices):
    INITIATED = "INITIATED", "Initiated"
    SUCCEEDED = "SUCCEEDED", "Succeeded"
    FAILED    = "FAILED", "Failed"
    REFUNDED  = "REFUNDED", "Refunded"

class Payment(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="payments")
    provider = models.CharField(max_length=32, default="stripe")  # or "jazzcash", "easypaisa", "paypal"
    status = models.CharField(max_length=10, choices=PaymentStatus.choices, default=PaymentStatus.INITIATED)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="PKR")
    external_id = models.CharField(max_length=120, blank=True)  # checkout/session id
    stripe_session_id = models.CharField(max_length=120, blank=True)       # "cs_test_..."
    stripe_payment_intent = models.CharField(max_length=120, blank=True) 
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
