from django.core.exceptions import ValidationError
from django.db import models
from django.contrib.auth.models import AbstractUser
from django_resized import ResizedImageField
from phonenumber_field.modelfields import PhoneNumberField
from django.utils.translation import gettext_lazy as _

from src.core.models import Gender


class UserType(models.TextChoices):
    ORGANIZER = "ORGANIZER", "Organizer"
    USER = "USER", "User"


class User(AbstractUser):
    email = models.EmailField(unique=True, max_length=200)
    profile_image = ResizedImageField(
        upload_to='users/images/profiles/', null=True, blank=True, size=[250, 250], quality=75,
        help_text='size of logo must be 250*250 and format must be png image file',
        crop=['middle', 'center'], force_format='PNG',
    )

    phone_number = PhoneNumberField(null=True, blank=True)
    location = models.ForeignKey('core.City', on_delete=models.SET_NULL, null=True, blank=True)
    dob = models.DateField(null=True, blank=True)
    gender = models.CharField(
        max_length=1, choices=Gender.choices, null=True, blank=True
    )
    job = models.CharField(max_length=100, null=True, blank=True)
    about = models.TextField(null=True, blank=True)
    referral_code = models.CharField(max_length=10, null=True, blank=True)
    user_type = models.CharField(
        max_length=10, choices=UserType.choices, default=UserType.USER,
        help_text="System users have multiple types [Admin, Lead and User], don't mix this with administrators (staff or superuser)"
    )

    interests = models.ManyToManyField(
        'core.Interest', related_name='user_interests', blank=True, null=True
    )
    vibes = models.ManyToManyField(
        'core.Vibe', related_name='user_vibes', blank=True, null=True
    )

    REQUIRED_FIELDS = ["username"]
    USERNAME_FIELD = "email"

    class Meta:
        ordering = ['-id']
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        if self.first_name and self.last_name:
            return f'{self.first_name} {self.last_name}'
        return self.username

    def user_representation(self):
        return f'{self.first_name} {self.last_name}' if self.first_name and self.last_name else self.username

    def delete(self, *args, **kwargs):
        self.profile_image.delete(save=True)
        super(User, self).delete(*args, **kwargs)

    @property
    def is_profile_completed(self):
        if self.profile_image and self.phone_number and self.location and self.dob:
            return True
        return False

    def save(self, *args, **kwargs):
        if not self.referral_code:
            self.referral_code = self.username
        super(User, self).save(*args, **kwargs)
