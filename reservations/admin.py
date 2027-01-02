from django.contrib import admin

from .models import Reservation


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    """Only to look at: a change here would leave the listing with the wrong status."""

    list_display = ("listing", "recipient", "collection_time", "status")
    list_filter = ("status",)
    list_select_related = ("listing", "recipient")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
