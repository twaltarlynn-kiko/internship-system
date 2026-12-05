"""Role-based access control helpers (Part 5)."""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def has_role(user, role):
    """True if the user belongs to the group `role` (superusers pass all)."""
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name=role).exists()


def role_required(*roles):
    """Restrict a view to users holding at least one of `roles`.

    - anonymous user  -> redirected to the login page
    - wrong role      -> PermissionDenied (HTTP 403 Forbidden)
    """

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not any(has_role(request.user, role) for role in roles):
                raise PermissionDenied
            return view_func(request, *args, **kwargs)

        return login_required(wrapper)

    return decorator
