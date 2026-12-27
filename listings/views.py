from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import User
from accounts.roles import role_required

from .forms import ListingForm
from .models import Listing


def show_listings(request):
    """The food that can still be collected, the nearest deadline first, for every role (FB-03)."""
    listings = Listing.objects.filter(
        status=Listing.Status.AVAILABLE, collection_deadline__gt=timezone.now()
    ).select_related("donor")
    return render(request, "listings/listings.html", {"listings": listings})


def show_listing(request, pk):
    """One listing with its status, for every role (FB-05)."""
    listing = get_object_or_404(Listing.objects.select_related("donor"), pk=pk)
    return render(request, "listings/listing.html", {"listing": listing})


@role_required(User.Role.DONOR)
def create_listing(request):
    # the donor is the logged-in user, never a field of the form
    form = ListingForm(request.POST or None, instance=Listing(donor=request.user))
    if form.is_valid():
        form.save()
        return redirect("listings")
    return render(request, "listings/create_listing.html", {"form": form})
