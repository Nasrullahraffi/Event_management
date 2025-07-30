from django.db.models.signals import post_save
from django.dispatch import receiver

from root import settings
from .models import UserNotificationsConfig

@receiver(post_save, sender=settings.AUTH_USER_MODEL, dispatch_uid="user_register_post")
def after_user_save(sender, instance, created, **kwargs):

    """
    Signal to create notification settings for each user
    """
    if not UserNotificationsConfig.objects.filter(user=instance).exists():
        UserNotificationsConfig.objects.get_or_create(user=instance)