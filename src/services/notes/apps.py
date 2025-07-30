from django.apps import AppConfig


class NotesAppConfig(AppConfig):
    name = 'src.services.notes'
    verbose_name = 'Note'
    verbose_name_plural = 'Notes'
    default_auto_config = 'django.db.models.BigAutoField'

    def ready(self):
        pass
