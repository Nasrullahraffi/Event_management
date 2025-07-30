from django.urls import include, path

app_name = 'notes'
urlpatterns = [
    path('notes/api/', include('src.services.notes.api.urls')),
]