from django.contrib.sites.models import Site
from faker import Faker

from root.settings import DOMAIN
from src.core.faker import CoreFaker
from src.services.accounts.faker import UserFaker

fake = Faker()

""" HELPERS """


def __print_start(model):
    print()
    print(f"__ BUILD: {model} START __")


def __print_ended(model):
    print(f"__ BUILD: {model} ENDED __")
    print()


""" BASIC """


def basic_configuration():
    sites = Site.objects.all()

    # SITE SETTINGS
    if sites:
        sites = sites[0]
        sites.domain = DOMAIN
        sites.name = DOMAIN
        sites.save()
        print(f"---- Site domain updated to {sites.domain}")
    else:
        Site.objects.create(
            domain=DOMAIN,
            name=DOMAIN,
        )
        print(f"---- Site domain created to {DOMAIN}")

def main():

    """ BASIC """
    basic_configuration()
    
    """ CORE APP """
    __print_start("CORE: COUNTRY")
    CoreFaker.country_fake()
    __print_ended("CORE: COUNTRY")
    
    __print_start("CORE: CITY")
    CoreFaker.city_fake()
    __print_ended("CORE: CITY")
    
    """  ACCOUNTS APP"""
    __print_start("USER: USER")
    UserFaker.user_fake()
    __print_ended("USER: USER")

    pass


if __name__ == '__main__':
    main()