from rest_framework import serializers
from ..models import Country, City, Interest, Day, Wisdom, GameCategory, Vibe


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = [
            'id', 'name', 'short_name', 'language', 'currency',
            'phone_code', 'flag', 'is_services_available', 'is_active'
        ]


class CountryShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ['id', 'name', 'short_name', 'flag']


class CitySerializer(serializers.ModelSerializer):
    country_name = serializers.CharField(source='country.name', read_only=True)

    class Meta:
        model = City
        fields = ['id', 'name', 'country', 'country_name', 'is_active']


class InterestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interest
        fields = ['id', 'name', 'added_by_user', 'count_used', 'is_active', 'created_on']
        read_only_fields = ['id', 'added_by_user', 'count_used', 'is_active', 'created_on']


class WisdomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wisdom
        fields = ['id', 'name', 'added_by_user', 'count_used', 'is_active', 'created_on']
        read_only_fields = ['id', 'added_by_user', 'count_used',  'is_active', 'created_on']


class VibeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vibe
        fields = ['id', 'name', 'added_by_user', 'count_used', 'is_active', 'created_on']
        read_only_fields = ['id', 'added_by_user', 'count_used', 'is_active', 'created_on']


class DaySerializer(serializers.ModelSerializer):
    class Meta:
        model = Day
        fields = '__all__'
        read_only_fields = ['id']


class GameCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = GameCategory
        fields = '__all__'
        read_only_fields = ['id', 'is_active', 'created_on']


class GameCategoryShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = GameCategory
        fields = ['id', 'name']


class HelperSerializer(serializers.Serializer):
    countries = CountrySerializer(many=True)
    cities = CitySerializer(many=True)
    interests = InterestSerializer(many=True)
    wisdoms = WisdomSerializer(many=True)
    days = DaySerializer(many=True)
    vibes = VibeSerializer(many=True)
    game_categories = GameCategorySerializer(many=True)
