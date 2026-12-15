from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrIfAuthenticatedReadOnly(BasePermission):
    def has_permission(self, request, view):
        return bool(
            (
                request.method in SAFE_METHODS
                and request.user
                and request.user.is_authenticated
            )
            or (request.user and request.user.is_staff)
        )


class ListCreatePermission(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if view.action == "list":
            return True
        if view.action == "create":
            return request.user.is_staff
        return False


class ListCreateRetrievePermission(ListCreatePermission):
    def has_permission(self, request, view):
        if view.action == "retrieve":
            return bool(request.user.is_authenticated)
        return super().has_permission(request, view)


class OrderPermission(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and view.action in ("list", "create")
        )
