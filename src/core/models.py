import uuid
from email.policy import default

from django.core.exceptions import ValidationError
from django.db import models
from django_resized import ResizedImageField

from phonenumber_field.modelfields import PhoneNumberField
from django.utils.translation import gettext_lazy as _


class Gender(models.TextChoices):
    M = 'M', _('MALE')
    F = 'F', _('FEMALE')


class DayChoice(models.TextChoices):
    MONDAY = 'Monday', _('MONDAY')
    TUESDAY = 'Tuesday', _('TUESDAY')
    WEDNESDAY = 'Wednesday', _('WEDNESDAY')
    THURSDAY = 'Thursday', _('THURSDAY')
    FRIDAY = 'Friday', _('FRIDAY')
    SATURDAY = 'Saturday', _('SATURDAY')
    SUNDAY = 'Sunday', _('SUNDAY')


class Country(models.Model):
    name = models.CharField(max_length=100, unique=True)
    short_name = models.CharField(max_length=2, unique=True, help_text='ISO 3166-1 alpha-2')
    language = models.CharField(max_length=3, default='en', help_text='ISO 639-1', null=True, blank=True)
    currency = models.CharField(max_length=3, default='USD', help_text='ISO 4217', null=True, blank=True)
    phone_code = models.CharField(max_length=4, default='+1', help_text='e.g. +1', null=True, blank=True)
    flag = ResizedImageField(
        upload_to='core/countries/flags', null=True, blank=True, size=[250, 250],
        crop=['middle', 'center'], quality=90,
        help_text='Country flag image', force_format='PNG',
    )

    is_services_available = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Countries'

    def __str__(self):
        return self.name


class City(models.Model):
    name = models.CharField(max_length=100)
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='cities')

    is_active = models.BooleanField(default=True)
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Cities'

    def __str__(self):
        return self.name


class Interest(models.Model):
    name = models.CharField(max_length=100, unique=True, null=False, blank=False)

    is_active = models.BooleanField(default=True)
    added_by_user = models.BooleanField(default=False, help_text='Indicates if the interest was added by a user')

    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_on']
        verbose_name_plural = 'Interests'

    @property
    def count_used(self):
        return self.user_interests.count()

    def __str__(self):
        return self.name


class Wisdom(models.Model):
    name = models.CharField(max_length=100, unique=True, null=False, blank=False)

    is_active = models.BooleanField(default=True)
    added_by_user = models.BooleanField(default=False, help_text='Indicates if the wisdom was added by a user')

    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_on']
        verbose_name_plural = 'Wisdom'

    @property
    def count_used(self):
        return self.user_wisdoms.count()

    def __str__(self):
        return self.name


class Vibe(models.Model):
    name = models.CharField(max_length=100, unique=True, null=False, blank=False)
    added_by_user = models.BooleanField(default=False, help_text='Indicates if the vibe was added by a user')

    is_active = models.BooleanField(default=True)
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_on']
        verbose_name_plural = 'Vibes'

    def __str__(self):
        return self.name

    @property
    def count_used(self):
        return self.user_vibes.count()


class Day(models.Model):
    name = models.CharField(max_length=10, unique=True, choices=DayChoice.choices, help_text='Day of the week')

    class Meta:
        ordering = ['id']
        verbose_name_plural = 'Days'

    def __str__(self):
        return self.name


class GameCategory(models.Model):
    name = models.CharField(max_length=255, unique=True)

    is_active = models.BooleanField(default=True)
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Game Categories'
        ordering = ['-id']

    def __str__(self):
        return self.name


class Application(models.Model):
    name = models.CharField(max_length=100, help_text='Application name', default='Exarth')
    short_name = models.CharField(max_length=10, help_text='Your application short name', default='EX')
    tagline = models.CharField(
        max_length=100, help_text='Your application business line', default='Your digital partner'
    )
    description = models.TextField(
        default="Your technology partner in innovations, automation and business intelligence.",
        help_text='Application description'
    )

    favicon = models.ImageField(
        upload_to='core/application/images', null=True, blank=True, help_text='Application favicon'
    )
    logo = models.ImageField(
        upload_to='core/application/images', null=True, blank=True,
        help_text='Application real colors logo'
    )
    logo_dark = models.ImageField(
        upload_to='core/application/images', null=True, blank=True, help_text='For dark theme only'
    )
    logo_light = models.ImageField(
        upload_to='core/application/images', null=True, blank=True, help_text='For light theme only'
    )

    contact_email1 = models.EmailField(
        max_length=100, default='support@exarth.com', help_text='Application contact email 1'
    )
    contact_email2 = models.EmailField(
        max_length=100, default='support@exarth.com', help_text='Application contact email 2'
    )
    contact_phone1 = PhoneNumberField(
        help_text='Application contact phone 1', default='+923419387283'
    )
    contact_phone2 = PhoneNumberField(
        help_text='Application contact phone 2', default='+923259575875'
    )

    address = models.CharField(
        max_length=255, help_text='office address', default='123 Main St, Abbotabad, KPK Pakistan'
    )
    latitude = models.DecimalField(max_digits=10, decimal_places=6, help_text='latitude', default=23.7)
    longitude = models.DecimalField(max_digits=10, decimal_places=6, help_text='longitude', default=90.3)

    terms_url = models.URLField(
        max_length=255, default='https://exarth.com/terms-of-use/', help_text='Terms and Conditions page link'
    )

    version = models.CharField(max_length=10, help_text='Current version', default='1.0.0')
    is_active = models.BooleanField(default=True)
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Application"
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self,  *args, **kwargs):

        if Application.objects.exists() and not self.pk:
            raise ValidationError("Only one record allowed.")
        super(Application, self).save(*args, **kwargs)