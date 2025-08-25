from rest_framework import serializers

from src.core.api.serializers import CitySerializer, InterestSerializer, VibeSerializer
from src.core.models import City
from ..models import User

class UserShortSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'profile_image']
        read_only_fields = ['id', 'email', 'profile_image']
        ref_name = 'AccountsUserShortSerializer'  # Unique ref_name



class UserSerializer(serializers.ModelSerializer):

    location = CitySerializer(read_only=True)
    interests = InterestSerializer(many=True)
    vibes = VibeSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'first_name', 'last_name', 'email', 'profile_image',
            'phone_number', 'location', 'dob', 'gender', 'job', 'about', 'referral_code', 'user_type',
            'interests', 'vibes', 'date_joined', 'last_login',

        ]
        read_only_fields = [
            'id', 'username', 'email', 'referral_code', 'user_type', 'is_active',
            'date_joined', 'last_login',
        ]
        ref_name = 'AccountsUserSerializer'  # Unique ref_name


class UserUpdateSerializer(serializers.ModelSerializer):
    location = serializers.PrimaryKeyRelatedField(
        queryset=City.objects.all(),
        required=False,
        allow_null=True
    )


    class Meta:
        model = User
        fields = [
            'id', 'username', 'first_name', 'last_name', 'email', 'profile_image',
            'phone_number', 'location', 'dob', 'gender', 'job', 'about', 'referral_code', 'user_type',
            'interests', 'vibes', 'is_active', 'date_joined', 'last_login', 'notification_settings'

        ]
        read_only_fields = [
            'id', 'username', 'email', 'referral_code', 'user_type', 'is_active', 'date_joined', 'last_login', 'notification_settings', 
        ]

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['location'] = CitySerializer(instance.location).data if instance.location else None
        representation['interests'] = InterestSerializer(instance.interests, many=True).data if instance.interests else []
        representation['vibes'] = VibeSerializer(instance.vibes, many=True).data if instance.vibes else []
        return representation
