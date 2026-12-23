from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import PermissionDenied

from .models import User


def may_open(user, role):
    """Say if the user may open a page for this role. An admin can open every page."""
    if not user.is_authenticated:
        return False  # Django then sends them to the login page
    if user.role in (role, User.Role.ADMIN):
        return True
    raise PermissionDenied  # Django answers with a 403


def role_required(role):
    """Limit a page to one role. Other roles get a 403, anonymous users go to the login page.

    On a function:  @role_required(User.Role.DONOR)
    On a class:     @method_decorator(role_required(User.Role.DONOR), name="dispatch")

    An admin gets in too, so a page about one listing still has to check who owns it (FB-04).
    """
    return user_passes_test(lambda user: may_open(user, role))
