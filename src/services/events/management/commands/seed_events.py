# src/services/events/management/commands/seed_events.py

import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from faker import Faker

# ✅ Correct imports (adjust to match INSTALLED_APPS in settings.py)
from src.services.events.models import (
    Event, EventCategory, Category, Venue, Organizer, EventStatus, EventType
)
from src.services.accounts.models import User, UserType

fake = Faker()

CATEGORY_IMAGES = {
    "Music": "media/seed_images/categories/music1.jpg",
    "Sports": "media/seed_images/categories/sports.jpg",
    "Tech": "media/seed_images/categories/tech1.jpg",
    "Food": "media/seed_images/categories/food.jpg",
}

EVENT_IMAGES = {
    "music": [
        "media/event_covers/music_event1.jpg",
        "media/event_covers/music_event2.jpg",
        "media/event_covers/music_event3.jpg",
        "media/event_covers/music_event4.jpg",
    ],
    "sports": [
        "media/event_covers/sport_event1.jpg",
        "media/event_covers/sport_event2.jpg",
        "media/event_covers/sport_event3.jpg",
    ],
    "food": [
        "media/event_covers/cooking_event1.jpg",
        "media/event_covers/cooking_event2.jpg",
        "media/event_covers/cooking_event3.jpg",
    ],
    "tech": [
        "media/event_covers/tech_event1.jpg",
        "media/event_covers/tech_event2.jpg",
        "media/event_covers/tech_event3.jpg",
        "media/event_covers/tech_events.jpg",
    ],
}


class Command(BaseCommand):
    help = "Seed categories, venues, and events into the database"

    def add_arguments(self, parser):
        parser.add_argument(
            "--events_per_category", type=int, default=5, help="Number of events per category"
        )

    def handle(self, *args, **kwargs):
        events_per_category = kwargs["events_per_category"]

        # --- Seed Categories ---
        categories = []
        for name, img in CATEGORY_IMAGES.items():
            cat, _ = Category.objects.get_or_create(
                name=name,
                defaults={"slug": name.lower(), "image": img},
            )
            categories.append(cat)
        self.stdout.write(self.style.SUCCESS(f"✅ Seeded {len(categories)} categories"))

        # --- Seed Venues ---
        venues = []
        for _ in range(5):
            v = Venue.objects.create(
                name=fake.company(),
                address=fake.address(),
                city=fake.city(),
                country=fake.country(),
                lat=random.uniform(-90, 90),
                lng=random.uniform(-180, 180),
            )
            venues.append(v)
        self.stdout.write(self.style.SUCCESS(f"✅ Seeded {len(venues)} venues"))

        # --- Ensure Organizers exist ---
        users = User.objects.filter(user_type=UserType.ORGANIZER)
        for u in users:
            Organizer.objects.get_or_create(
                user=u,
                defaults={"org_name": f"{u.first_name}'s Org", "support_email": u.email},
            )
        organizers = Organizer.objects.all()
        if not organizers.exists():
            self.stdout.write(self.style.ERROR("❌ No organizers found! Seed users first with organizer type."))
            return
        self.stdout.write(self.style.SUCCESS(f"✅ Found {organizers.count()} organizers"))

        # --- Seed Events ---
        event_count = 0
        for cat in categories:
            for _ in range(events_per_category):
                organizer = random.choice(organizers)
                venue = random.choice(venues)

                title = f"{cat.name} Event {fake.word().capitalize()}"
                start_at = timezone.now() + timedelta(days=random.randint(1, 30))
                end_at = start_at + timedelta(hours=4)

                image_list = EVENT_IMAGES.get(cat.name.lower(), [])
                cover_image = random.choice(image_list) if image_list else ""

                event = Event.objects.create(
                    organizer=organizer,
                    title=title,
                    description=fake.paragraph(nb_sentences=5),
                    type=random.choice([EventType.IN_PERSON, EventType.ONLINE, EventType.HYBRID]),
                    status=random.choice([EventStatus.PUBLISHED, EventStatus.DRAFT]),
                    start_at=start_at,
                    end_at=end_at,
                    tz="Asia/Karachi",
                    venue=venue,
                    cover_image=cover_image,
                    published_at=start_at - timedelta(days=7),
                )

                EventCategory.objects.create(event=event, category=cat)
                event_count += 1

        self.stdout.write(self.style.SUCCESS(f"🎉 Seeded {event_count} events across {len(categories)} categories"))
