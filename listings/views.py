from django.shortcuts import get_object_or_404, render

from .models import Listing


def show_listing(request, pk):
    """One listing with its status, for every role (FB-05)."""
    listing = get_object_or_404(Listing.objects.select_related("donor"), pk=pk)
    return render(request, "listings/listing.html", {"listing": listing})
