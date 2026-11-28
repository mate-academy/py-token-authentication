from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrIfAuthenticatedReadOnly(BasePermission):
    """
    Administrator (is_staff) can do everything.
    Normal authenticated user - only safe methods.
    """

    def has_permission(self, request, view):
        user = request.user
        return bool(
            (request.method in SAFE_METHODS and user and user.is_authenticated)
            or (user and user.is_staff)
        )
