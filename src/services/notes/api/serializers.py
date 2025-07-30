from rest_framework import serializers

from src.services.notes.models import Note


class NoteSerializer(serializers.ModelSerializer):

    class Meta:
        model = Note
        fields = "__all__"
        read_only_fields = ["id", "user", "created_at", "updated_at"]
