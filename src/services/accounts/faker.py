from django.db import IntegrityError
from faker import Faker
from src.services.accounts.models import User

from src.core.models import City

fake = Faker()


class UserFaker:

    @staticmethod
    def user_fake():
        users = []
        for _ in range(20):
            user = {
                "username": fake.user_name(),
                "email": fake.email(),
                "first_name": fake.first_name(),
                "last_name": fake.last_name(),
                "password": fake.password(
                    length=12, special_chars=True, digits=True,
                    upper_case=True, lower_case=True
                ),
            }
            users.append(user)

        for user in users:
            username = user["username"]
            email = user["email"]
            first_name = user["first_name"]
            last_name = user["last_name"]
            password = user["password"]

            try:
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                    password=password,
                )

                user.location = City.objects.order_by("?").first()
                # get random from USER_TYPE_CHOICES
                user.phone_number = fake.phone_number()
                user.dob = fake.date_of_birth(tzinfo=None, minimum_age=18, maximum_age=80)
                user.save()

                print(f"---- object: {email} created.")
            except IntegrityError as e:
                print(e.__str__())


if __name__ == "__main__":
    UserFaker.user_fake()
