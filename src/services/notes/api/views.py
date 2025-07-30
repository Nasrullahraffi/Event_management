from rest_framework import viewsets, status, permissions
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.response import Response
from ..models import Note
from .serializers import NoteSerializer
from django.shortcuts import get_object_or_404


class NoteListCreateAPIView(ListCreateAPIView):
    """
    AUTH: required<br>
    ACTION: list, create<br>
    DESCRIPTION: List all notes for the authenticated user and create a new note<br>
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = NoteSerializer

    def get_queryset(self):
        """
        Return a list of all notes for the authenticated user.
        """
        requested_user = self.request.user
        return Note.objects.filter(user=requested_user)

    def perform_create(self, serializer):
        """
        Save the new note object with the authenticated user.
        """
        serializer.save(user=self.request.user)



class NoteDetailRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    """
    AUTH: required<br>
    ACTION: retrieve, update, destroy<br>
    DESCRIPTION: Retrieve, update or delete a note by its ID<br>
    """
    permission_classes = [permissions.IsAuthenticated]
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

    def get_object(self):
        """
        Retrieve the note object by its ID.
        """
        requested_user = self.request.user
        note = get_object_or_404(Note, pk=self.kwargs['pk'], user=requested_user)

        return note