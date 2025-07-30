from rest_framework.generics import get_object_or_404

from src.services.accounts.models import UserType
from src.services.community.api.utils import is_user_lead_of_ooba, is_user_member_of_ooba

from rest_framework.permissions import BasePermission, AllowAny

from src.services.community.models import Ooba


class OobaPermission(BasePermission):
    """
    Allows access only to admin or lead users.
    """

    def has_permission(self, request, view):
        user = request.user
        method = request.method

        if method == 'GET':
            return True

        return (
            user and user.is_authenticated and
            (user.user_type == UserType.ADMIN or user.user_type == UserType.LEAD)
        )


class OobaStrictPermission(BasePermission):
    """
    Allows access only to admin or lead users.
    """

    def has_permission(self, request, view):
        user = request.user
        return (
            user and user.is_authenticated and
            (user.user_type == UserType.ADMIN or user.user_type == UserType.LEAD)
        )


class UserOnlyPermission(BasePermission):
    """
    Allows access only to admin or lead users.
    """

    def has_permission(self, request, view):
        user = request.user
        return user and user.is_authenticated and user.user_type == UserType.USER
