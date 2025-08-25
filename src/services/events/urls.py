from django.urls import include, path

app_name = 'events'
urlpatterns = [
    path('events/api/', include('src.services.events.api.urls')),
]