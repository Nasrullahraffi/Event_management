from django.urls import path

from src.services.notes.api.views import (
    NoteListCreateAPIView,
    NoteDetailRetrieveUpdateDestroyAPIView,
)

urlpatterns = [
    path('note/', NoteListCreateAPIView.as_view(), name='note-list-create'),
    path('note/<int:pk>/', NoteDetailRetrieveUpdateDestroyAPIView.as_view(), name='note-detail-update-destroy'),
]