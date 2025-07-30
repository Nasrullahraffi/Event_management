from django.contrib import admin

from src.services.notes.models import Note


@admin.register(Note)
class ModelNameAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'user', 'created_at', 'updated_at']
    search_fields = ['title', 'user__email', 'user__username']
