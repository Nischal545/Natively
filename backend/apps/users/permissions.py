from rest_framework import permissions


class IsAdminUser(permissions.BasePermission):
    """
    Independent permission class ensuring access is strictly granted to verified administrators.
    Never relies on frontend hiding of UI components.
    """

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_active
            and not request.user.is_deleted
            and request.user.is_staff
            and request.user.role in ("admin", "superuser")
        )


class IsModeratorOrAdmin(permissions.BasePermission):
    """
    Permission class for editorial and moderation actions.
    """

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_active
            and not request.user.is_deleted
            and request.user.is_staff
            and request.user.role in ("moderator", "admin", "superuser")
        )


class IsActiveLearner(permissions.BasePermission):
    """
    Ensures user is authenticated, active, and not soft-deleted.
    """

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_active
            and not request.user.is_deleted
        )
