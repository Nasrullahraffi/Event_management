from rest_framework import generics, filters
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from ..models import Country, City, Interest, Wisdom, Day, Vibe, GameCategory
from .serializers import CountrySerializer, CitySerializer, HelperSerializer, InterestSerializer, WisdomSerializer, \
    DaySerializer, VibeSerializer, GameCategorySerializer


class HelperAPIView(generics.ListAPIView):
    serializer_class = HelperSerializer
    """ COMBINATION OF ALL THESE (CITIES LIST, COUNTRIES LIST, USER TYPES LIST) """

    def list(self, request, *args, **kwargs):

        countries = Country.objects.filter(is_active=True)
        cities = City.objects.filter(is_active=True)
        interests = Interest.objects.filter(is_active=True)
        wisdoms = Wisdom.objects.filter(is_active=True)
        days = Day.objects.all()
        vibes = Vibe.objects.all()
        game_categories = GameCategory.objects.filter(is_active=True)

        return Response({
            'countries': CountrySerializer(countries, many=True).data,
            'cities': CitySerializer(cities, many=True).data,
            'interests': InterestSerializer(interests, many=True).data,
            'wisdoms': WisdomSerializer(wisdoms, many=True).data,
            'days': DaySerializer(days, many=True).data,
            'vibes': VibeSerializer(vibes, many=True).data,
            'game_categories': GameCategorySerializer(game_categories, many=True).data
        })

class CountryListAPIView(generics.ListAPIView):
    queryset = Country.objects.filter(is_active=True)
    serializer_class = CountrySerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['name']


class GameCategoryListAPIView(ListAPIView):
    queryset = GameCategory.objects.filter()
    serializer_class = GameCategorySerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['name']


class CityListAPIView(generics.ListAPIView):
    queryset = City.objects.filter(is_active=True)
    serializer_class = CitySerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["country"]
    search_fields = ['name']


class InterestListAPIView(generics.ListCreateAPIView):
    queryset = Interest.objects.filter(is_active=True)
    serializer_class = InterestSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['added_by_user']
    search_fields = ['name']

    def perform_create(self, serializer):
        serializer.save(added_by_user=True)


class WisdomListAPIView(generics.ListCreateAPIView):
    queryset = Wisdom.objects.filter(is_active=True)
    serializer_class = WisdomSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['added_by_user']
    search_fields = ['name']

    def perform_create(self, serializer):
        serializer.save(added_by_user=True)


class VibeListAPIView(generics.ListCreateAPIView):
    queryset = Vibe.objects.filter(is_active=True)
    serializer_class = VibeSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['added_by_user']
    search_fields = ['name']

    def perform_create(self, serializer):
        serializer.save(added_by_user=True)


class DayListAPIView(generics.ListAPIView):
    queryset = Day.objects.all()
    serializer_class = DaySerializer
