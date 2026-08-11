from rest_framework import permissions

class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    Дозволяє редагування та видалення лише автору локації.
    Усі інші можуть лише переглядати (GET-запити).
    """

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        return obj.author == request.user or request.user.is_staff