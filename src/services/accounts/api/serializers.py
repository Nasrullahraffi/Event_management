from rest_framework import serializers

from src.core.api.serializers import CitySerializer, WisdomSerializer, InterestSerializer, VibeSerializer
from src.core.models import City
from ..models import User, UserNotificationsConfig, UserWisdom


class UserWisdomSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserWisdom
        fields = ['id', 'user', 'wisdom', 'description', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']
        ref_name = 'AccountsUserWisdomSerializer'  # Unique ref_name

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['wisdom'] = WisdomSerializer(instance.wisdom).data if instance.wisdom else None
        return representation


class UserShortSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'profile_image']
        read_only_fields = ['id', 'email', 'profile_image']
        ref_name = 'AccountsUserShortSerializer'  # Unique ref_name


class UserNotificationsConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserNotificationsConfig
        fields = [
            'id', 'user', 'on_new_members', 'on_event_reminders', 'on_invitations',
            'on_new_posts', 'on_comments', 'on_quotes'
        ]
        read_only_fields = ['id', 'user']


class UserSerializer(serializers.ModelSerializer):

    location = CitySerializer(read_only=True)
    wisdoms = UserWisdomSerializer(many=True)
    interests = InterestSerializer(many=True)
    vibes = VibeSerializer(many=True, read_only=True)
    notification_settings = UserNotificationsConfigSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'first_name', 'last_name', 'email', 'profile_image',
            'phone_number', 'location', 'dob', 'gender', 'job', 'about', 'referral_code', 'user_type',
            'interests', 'wisdoms', 'vibes', 'date_joined', 'last_login', 'notification_settings'

        ]
        read_only_fields = [
            'id', 'username', 'email', 'referral_code', 'user_type', 'is_active',
            'date_joined', 'last_login', 'notification_settings', 'wisdoms'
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
            'id', 'username', 'email', 'referral_code', 'user_type', 'is_active', 'date_joined', 'last_login', 'notification_settings', 'wisdoms'
        ]

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['location'] = CitySerializer(instance.location).data if instance.location else None
        representation['wisdoms'] = WisdomSerializer(instance.wisdoms, many=True).data if instance.wisdoms else []
        representation['interests'] = InterestSerializer(instance.interests, many=True).data if instance.interests else []
        representation['vibes'] = VibeSerializer(instance.vibes, many=True).data if instance.vibes else []
        representation['notification_settings'] = UserNotificationsConfigSerializer(instance.notification_settings).data if instance.notification_settings else None
        return representation
