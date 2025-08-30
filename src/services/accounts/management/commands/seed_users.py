import random
from django.core.management.base import BaseCommand
from faker import Faker
from src.services.accounts.models import User, UserType
from src.core.models import City, Interest, Vibe, Gender

fake = Faker()

class Command(BaseCommand):
    help = "Seed dummy users into the database"

    def add_arguments(self, parser):
        parser.add_argument(
            "--total", type=int, default=10, help="Number of users to create"
        )

    def handle(self, *args, **kwargs):
        total = kwargs["total"]

        cities = list(City.objects.all())
        interests = list(Interest.objects.all())
        vibes = list(Vibe.objects.all())

        for _ in range(total):
            first_name = fake.first_name()
            last_name = fake.last_name()
            email = fake.unique.email()
            username = email.split("@")[0]

            user = User.objects.create_user(
                email=email,
                username=username,
                first_name=first_name,
                last_name=last_name,
                password="password123",
                phone_number=fake.phone_number(),
                dob=fake.date_of_birth(minimum_age=18, maximum_age=50),
                gender=random.choice([g[0] for g in Gender.choices]),
                job=fake.job(),
                about=fake.sentence(nb_words=12),
                user_type=random.choice([UserType.USER, UserType.ORGANIZER]),
                location=random.choice(cities) if cities else None,
            )

            # Assign random interests & vibes
            if interests:
                user.interests.set(random.sample(interests, k=min(3, len(interests))))
            if vibes:
                user.vibes.set(random.sample(vibes, k=min(2, len(vibes))))

            user.save()

        self.stdout.write(
            self.style.SUCCESS(f"Successfully created {total} dummy users ✅")
        )
