from django.contrib.admin import AdminSite

from accounts.models import User
from accounts.roles import may_open


class FoodBridgeAdminSite(AdminSite):
    """The admin site is a page for admins like any other: the role decides who gets in."""

    def has_permission(self, request):
        return may_open(request.user, User.Role.ADMIN)
