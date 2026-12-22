from django.contrib.admin.apps import AdminConfig


class FoodBridgeAdminConfig(AdminConfig):
    default_site = "config.admin.FoodBridgeAdminSite"
