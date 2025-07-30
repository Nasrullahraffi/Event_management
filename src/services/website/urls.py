from django.urls import path
from .views import (
    HomeView,
    AboutView,
    ContactView,
    PrivacyView,
    TermsView,
)

app_name = 'website'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('about-us/', AboutView.as_view(), name='about'),
    path('contact-us/', ContactView.as_view(), name='contact'),
    path('policies/', PrivacyView.as_view(), name='privacy'),
    path('terms/', TermsView.as_view(), name='terms'),
]