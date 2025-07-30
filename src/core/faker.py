from django.db import IntegrityError

from src.core.models import Country, City
from faker import Faker
fake = Faker()

class CoreFaker:

    @staticmethod
    def country_fake():
        countries = [
            {
                'name': 'United States',
                'short_name': 'US',
                'language_code': 'en_US',
                'currency_code': 'USD',
                'phone_code': '+1'
            },
            {
                'name': 'United Kingdom',
                'short_name': 'UK',
                'language_code': 'en_GB',
                'currency_code': 'GBP',
                'phone_code': '+44'
            },
            {
                'name': 'Canada',
                'short_name': 'CA',
                'language_code': 'en_CA',
                'currency_code': 'CAD',
                'phone_code': '+1'
            },
        ]

        for country in countries:
            name = country['name']
            short_name = country['short_name']
            language_code = country['language_code']
            currency_code = country['currency_code']
            phone_code = country['phone_code']

            try:
                Country.objects.create(
                    name=name, short_name=short_name, language=language_code,
                    currency=currency_code,
                    phone_code=phone_code
                )

                print(f"---- object: {country['name']} faked.")
            except IntegrityError as e:
                print(e.__str__())


    @staticmethod
    def city_fake():
        cities = [
            {
                'name': 'New York',
                'country': 'US'
            },
            {
                'name': 'Los Angeles',
                'country': 'US'
            },
            {
                'name': 'London',
                'country': 'UK'
            },
            {
                'name': 'Manchester',
                'country': 'UK'
            },
            {
                'name': 'Toronto',
                'country': 'CA'
            },
            {
                'name': 'Vancouver',
                'country': 'CA'
            },
        ]

        for city in cities:
            name = city['name']
            country = Country.objects.get(short_name=city['country'])

            try:
                City.objects.create(name=name, country=country)
                print(f"---- object: {city['name']} faked.")
            except IntegrityError as e:
                print(e.__str__())
