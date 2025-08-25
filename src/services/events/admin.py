# events/admin.py
from django.contrib import admin
from .models import (
    Organizer, Venue, Category, Event, EventCategory,
    TicketType, Booking, BookingItem, Ticket, Payment
)

class TicketTypeInline(admin.TabularInline):
    model = TicketType
    extra = 1

class EventCategoryInline(admin.TabularInline):
    model = EventCategory
    extra = 1

@admin.register(TicketType)
class TicketTypeAdmin(admin.ModelAdmin):
    list_display = ["id", "event", "name", "price", "currency", "capacity", "max_per_user", "sales_start_at", "sales_end_at", "is_active"]
    list_filter = ["event", "is_active"]
    search_fields = ["name", "event__title"]

@admin.register(Organizer)
class OrganizerAdmin(admin.ModelAdmin):
    list_display = ["id", "org_name", "user", "support_email"]
    search_fields = ["org_name", "user__email"]

@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "city", "country", "lat", "lng"]
    search_fields = ["name", "city", "country"]

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "slug"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name", "slug"]

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ["id", "title", "organizer", "type", "status", "start_at", "end_at", "venue"]
    list_filter = ["status", "type", "categories"]
    search_fields = ["title", "organizer__org_name", "venue__name", "venue__city"]
    date_hierarchy = "start_at"
    inlines = [TicketTypeInline, EventCategoryInline]
    autocomplete_fields = ["organizer", "venue", "categories"]

class BookingItemInline(admin.TabularInline):
    model = BookingItem
    extra = 0
    readonly_fields = ["ticket_type", "quantity", "unit_price"]

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "event", "status", "amount_total", "currency", "created_at", "confirmed_at"]
    list_filter = ["status", "currency"]
    search_fields = ["user__email", "event__title"]
    date_hierarchy = "created_at"
    inlines = [BookingItemInline]
    
    
@admin.register(BookingItem)
class BookingItemAdmin(admin.ModelAdmin):
    list_display = ["id", "booking", "ticket_type", "quantity", "unit_price"]

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ["id", "booking_item", "owner_name", "owner_email", "issued_at", "checked_in_at"]
    list_filter = ["checked_in_at"]
    search_fields = ["owner_email", "booking_item__booking__user__email", "code"]
    readonly_fields = ["issued_at"]

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ["id", "booking", "provider", "status", "amount", "currency", "external_id", "created_at", "updated_at"]
    list_filter = ["provider", "status", "currency"]
    search_fields = ["booking__user__email", "external_id"]
    readonly_fields = ["created_at", "updated_at"]
