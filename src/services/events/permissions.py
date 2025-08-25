from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsOrganizer(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and getattr(request.user, "user_type", None) == "ORGANIZER")

class IsOwnerOrganizer(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        organizer = getattr(request.user, "organizer_profile", None)
        return organizer and getattr(obj, "organizer_id", None) == organizer.id
