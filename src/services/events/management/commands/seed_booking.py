import random
import uuid
from decimal import Decimal
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from faker import Faker

from src.services.events.models import (
    Event, TicketType, Booking, BookingItem, Ticket, Payment,
    BookingStatus, PaymentStatus
)
from src.services.accounts.models import User, UserType

fake = Faker()

TICKET_TYPE_CHOICES = ["VIP", "PREMIUM", "REGULAR", "FREE"]


class Command(BaseCommand):
    help = "Seed ticket types, bookings, booking items, tickets, and payments for existing events/users"

    def add_arguments(self, parser):
        parser.add_argument("--bookings", type=int, default=20)

    def handle(self, *args, **kwargs):
        booking_count = kwargs["bookings"]

        # --- Ensure events exist ---
        events = list(Event.objects.all())
        if not events:
            self.stdout.write(self.style.ERROR("❌ No events found. Seed events first."))
            return

        # --- Ensure users exist ---
        users = list(User.objects.filter(user_type=UserType.USER))
        if not users:
            self.stdout.write(self.style.ERROR("❌ No users found. Seed users first."))
            return

        # --- Ticket Types ---
        for e in events:
            for t in TICKET_TYPE_CHOICES:
                if not TicketType.objects.filter(event=e, type=t).exists():
                    TicketType.objects.create(
                        event=e,
                        name=f"{t} Pass",
                        type=t,
                        price=Decimal(random.choice([0, 500, 1000, 2500])) if t != "FREE" else Decimal("0.00"),
                        currency="PKR",
                        capacity=random.randint(50, 200),
                        max_per_user=random.randint(1, 5),
                        sales_start_at=e.start_at - timedelta(days=10),
                        sales_end_at=e.start_at - timedelta(days=1),
                    )
        self.stdout.write(self.style.SUCCESS("🎫 Ticket types ensured for all events"))

        # --- Bookings ---
        all_ticket_types = list(TicketType.objects.all())
        bookings = []

        for _ in range(booking_count):
            user = random.choice(users)
            ticket_type = random.choice(all_ticket_types)
            event = ticket_type.event

            # Check if user already has a booking for this event with this ticket type
            if Booking.objects.filter(user=user, event=event, items__ticket_type=ticket_type).exists():
                continue

            quantity = random.randint(1, 3)
            amount_total = ticket_type.price * quantity

            booking = Booking.objects.create(
                user=user,
                event=event,
                amount_total=amount_total,
                currency="PKR",
                status=random.choice(list(BookingStatus.values)),
                confirmed_at=timezone.now() if random.choice([True, False]) else None,
            )

            item = BookingItem.objects.create(
                booking=booking,
                ticket_type=ticket_type,
                quantity=quantity,
                unit_price=ticket_type.price,
            )

            # Create tickets per quantity
            for _ in range(quantity):
                Ticket.objects.create(
                    booking_item=item,
                    owner_name=f"{user.first_name} {user.last_name}",
                    owner_email=user.email,
                )

            # Create payment
            Payment.objects.create(
                booking=booking,
                provider=random.choice(["stripe", "paypal", "jazzcash", "easypaisa"]),
                status=random.choice(list(PaymentStatus.values)),
                amount=amount_total,
                currency="PKR",
                external_id=str(uuid.uuid4()),
                stripe_session_id=f"cs_test_{uuid.uuid4().hex[:10]}",
                stripe_payment_intent=f"pi_{uuid.uuid4().hex[:10]}",
            )

            bookings.append(booking)

        self.stdout.write(self.style.SUCCESS(f"💳 Created {len(bookings)} bookings with tickets and payments"))
