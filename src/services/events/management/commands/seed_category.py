import random
from django.core.management.base import BaseCommand
from django.core.files import File
from src.services.events.models import Category

CATEGORY_IMAGES = {
    "Music": "media/seed_images/categories/music1.jpg",
    "Sports": "media/seed_images/categories/sports.jpg",
    "Tech": "media/seed_images/categories/tech1.jpg",
    "Food": "media/seed_images/categories/food.jpg",
}

class Command(BaseCommand):
    help = "Seed categories with images"

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Seeding categories..."))

        for name, img_path in CATEGORY_IMAGES.items():
            # Use slugify logic if your model auto-generates slugs
            slug = name.lower()

            category, created = Category.objects.get_or_create(
                slug=slug,
                defaults={"name": name},
            )

            # Always update image if missing
            if not category.image:
                try:
                    with open(img_path, "rb") as f:
                        category.image.save(f"{slug}.jpg", File(f), save=True)
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"{'Created' if created else 'Updated'} category '{name}' with image {img_path}"
                        )
                    )
                except FileNotFoundError:
                    self.stdout.write(self.style.ERROR(f"⚠️ Image not found for {name}: {img_path}"))

        self.stdout.write(self.style.SUCCESS("✅ Categories seeded successfully."))
