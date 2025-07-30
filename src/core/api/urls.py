from django.urls import path
from .views import (
    HelperAPIView,
    CountryListAPIView,
    CityListAPIView,
    InterestListAPIView,
    WisdomListAPIView,
    DayListAPIView,
    VibeListAPIView,
    GameCategoryListAPIView
)

urlpatterns = [
    path('', HelperAPIView.as_view(), name='helper'),
    path('countries/', CountryListAPIView.as_view(), name='countries-list'),
    path('cities/', CityListAPIView.as_view(), name='cities-list'),
    path('interests/', InterestListAPIView.as_view(), name='interests-list'),
    path('wisdoms/', WisdomListAPIView.as_view(), name='wisdoms-list'),
    path('vibes/', VibeListAPIView.as_view(), name='vibes-list'),
    path('days/', DayListAPIView.as_view(), name='days-list'),
    path('game-categories/', GameCategoryListAPIView.as_view(), name='game-categories-list'),
]
