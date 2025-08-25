import stripe
from django.conf import settings

def stripe_init():
    stripe.api_key = settings.STRIPE_SECRET_KEY
    return stripe

def build_line_items(booking):
    """
    Convert BookingItems -> Stripe Checkout line_items (price_data inline).
    """
    items = []
    for bi in booking.items.select_related("ticket_type"):
        tt = bi.ticket_type
        unit = int(round(float(bi.unit_price) * 100))  # smallest unit
        items.append({
            "quantity": bi.quantity,
            "price_data": {
                "currency": booking.currency.lower(),
                "unit_amount": unit,
                "product_data": {
                    "name": f"{booking.event.title} - {tt.name}",
                },
            },
        })
    return items