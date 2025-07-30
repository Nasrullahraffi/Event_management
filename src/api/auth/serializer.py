from django.contrib.auth import get_user_model
from rest_framework import serializers


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = [
            'pk', 'email', 'username', 'first_name', 'last_name'
        ]
        read_only_fields = ['pk', 'email']



class PasswordSerializer(serializers.Serializer):
    password = serializers.CharField(required=True, write_only=True)