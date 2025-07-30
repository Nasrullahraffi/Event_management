from django.core.exceptions import ValidationError
from rest_framework import serializers
from rest_framework.generics import get_object_or_404, UpdateAPIView, RetrieveAPIView, \
    ListAPIView, CreateAPIView, DestroyAPIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.status import HTTP_404_NOT_FOUND

from .serializers import UserSerializer, UserUpdateSerializer, UserNotificationsConfigSerializer, UserWisdomSerializer
from ..models import User, UserNotificationsConfig, UserWisdom


class UserUpdateAPIView(UpdateAPIView):
    """
    UPDATE: user details, this is not profile, as we know each user type has different type of profiles<br>
    AUTH: Admin can update any user, User can only update his account<br>
    """
    queryset = User.objects.all()
    serializer_class = UserUpdateSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        target_user_id = self.kwargs.get('pk')
        user = get_object_or_404(User, pk=target_user_id)

        # if admin or logged in user
        if self.request.user.is_staff or self.request.user == user:
            return user

        return HTTP_404_NOT_FOUND


class UserRetrieveAPIView(RetrieveAPIView):
    """
    UPDATE: user details, this is not profile, as we know each user type has different type of profiles<br>
    AUTH: Admin can update any user, User can only update his account<br>
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]


class NotificationUpdateAPIView(UpdateAPIView):
    queryset = UserNotificationsConfig.objects.all()
    serializer_class = UserNotificationsConfigSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        notification_id = self.kwargs.get('pk')
        notification = get_object_or_404(UserNotificationsConfig, pk=notification_id)

        # if admin or logged in user
        if self.request.user.is_staff or self.request.user == notification.user:
            return notification

        return HTTP_404_NOT_FOUND


class UserWisdomCreateAPIView(CreateAPIView):
    """
    AUTH: Authenticated users only<br>
    POST: Add a wisdom to the user's wisdoms<br>
    """
    serializer_class = UserWisdomSerializer
    queryset = UserWisdom.objects.all()
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        # CHECK IF ALREADY EXISTS

        wisdom = serializer.validated_data.get('wisdom')
        if UserWisdom.objects.filter(user=self.request.user, wisdom=wisdom).exists():

            raise serializers.ValidationError(
                {"wisdom": ["This wisdom is already added to your wisdoms."]}
            )

        # SAVE THE WISDOM
        user = self.request.user
        serializer.save(user=user)


class UserWisdomUpdateDestroyAPIView(UpdateAPIView, DestroyAPIView):
    """
    AUTH: Authenticated users only<br>
    DELETE: Remove wisdom from the user's wisdoms<br>
    """
    serializer_class = UserWisdomSerializer
    queryset = UserWisdom.objects.all()
    permission_classes = [IsAuthenticated]

    def get_object(self):
        wisdom_id = self.kwargs.get('pk')
        wisdom = get_object_or_404(UserWisdom, pk=wisdom_id)

        # if admin or logged in user
        if self.request.user.is_staff or self.request.user == wisdom.user:
            return wisdom

        return HTTP_404_NOT_FOUND


class WhoAmIAPIView(RetrieveAPIView):
    """
    GET: user details, this is not profile, as we know each user type has different type of profiles<br>
    AUTH: Admin can update any user, User can only update his account<br>
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class RecommendUsers(ListAPIView):
    """
    GET: List of users that are recommended based on the current interests and wisdoms<br>
    AUTH: Authenticated users only<br>
    ALERT: for now this is a placeholder that returns all users except the current user<br>
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return User.objects.none()

        # Here you would implement your logic to filter users based on interests and wisdoms
        # For now, let's return all users as a placeholder
        return User.objects.filter(is_active=True).exclude(id=user.id).order_by('?')
