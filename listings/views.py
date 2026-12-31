from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import User
from accounts.roles import role_required

from .forms import ListingForm, SearchForm
from .models import Listing


def show_listings(request):
    """The food that can still be collected, the nearest deadline first, for every role (FB-03).

    The filters work together (FB-06).
    """
    form = SearchForm(request.GET)
    listings = Listing.objects.filter(
        status=Listing.Status.AVAILABLE, collection_deadline__gt=timezone.now()
    ).select_related("donor")
    if form.is_valid():
        text, category, location = (form.cleaned_data[name] for name in ("text", "category", "location"))
        if text:
            listings = listings.filter(Q(title__icontains=text) | Q(description__icontains=text))
        if category:
            listings = listings.filter(category=category)
        if location:
            listings = listings.filter(location__icontains=location)
    else:
        listings = listings.none()
    return render(request, "listings/listings.html", {"form": form, "listings": listings})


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
