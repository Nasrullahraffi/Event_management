from django.apps import AppConfig


class EventsAppConfig(AppConfig):
    name = 'src.services.events'
    verbose_name = 'Event'
    verbose_name_plural = 'Events'
    default_auto_config = 'django.db.models.BigAutoField'

    def ready(self):
        import src.services.events.signals
