from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class FoodBridgeUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("FoodBridge", {"fields": ("role", "organisation")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("FoodBridge", {"fields": ("role", "organisation")}),)
    list_display = ("username", "organisation", "role", "is_staff")
    list_filter = ("role",) + UserAdmin.list_filter
