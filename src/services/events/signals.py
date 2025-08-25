# events/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from io import BytesIO
import qrcode
from django.core.files.base import ContentFile
from .models import Booking, BookingItem, Ticket, BookingStatus

@receiver(post_save, sender=Booking)
def issue_tickets_on_confirm(sender, instance: Booking, created, **kwargs):
    if instance.status != BookingStatus.CONFIRMED:
        return
    # idempotency: skip if already issued
    if Ticket.objects.filter(booking_item__booking=instance).exists():
        return
    for item in instance.items.select_related("ticket_type"):
        for _ in range(item.quantity):
            t = Ticket.objects.create(
                booking_item=item,
                owner_name=instance.user.get_full_name() or instance.user.username or instance.user.email,
                owner_email=instance.user.email,
            )
            # QR image
            img = qrcode.make(str(t.code))
            buf = BytesIO()
            img.save(buf, format="PNG")
            t.qr_image.save(f"{t.code}.png", ContentFile(buf.getvalue()), save=True)
