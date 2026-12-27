from django.contrib import admin

from .models import Listing


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ("title", "donor", "category", "quantity", "unit", "collection_deadline", "status")
    list_filter = ("status", "category")
    search_fields = ("title", "description", "location")
    readonly_fields = ("created_at", "updated_at")
