from django.conf import settings
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import User
from accounts.roles import role_required
from reservations.repository import DatabaseReservations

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
    # until the charity dashboard (FB-10), a charity finds its reservations here
    reservations = DatabaseReservations().active_of(request.user)
    return render(
        request, "listings/listings.html", {"form": form, "listings": listings, "reservations": reservations}
    )


def show_listing(request, pk):
    """One listing with its status, for every role (FB-05).

    Only the donor of the food, the charity that reserved it and an admin see who reserved it (FB-07).
    """
    listing = get_object_or_404(Listing.objects.select_related("donor"), pk=pk)
    reservation = DatabaseReservations().active_for(listing)
    if reservation and not reservation.can_be_seen_by(request.user):
        reservation = None
    can_cancel = bool(reservation) and reservation.can_be_cancelled_by(request.user)
    can_reserve = (
        settings.RESERVATIONS_ON
        and request.user.role == User.Role.RECIPIENT
        and listing.current_status == Listing.Status.AVAILABLE
    )
    can_confirm = (
        reservation
        and listing.can_be_confirmed_by(request.user)
        and listing.current_status == Listing.Status.RESERVED
    )
    return render(
        request,
        "listings/listing.html",
        {
            "listing": listing,
            "reservation": reservation,
            "can_cancel": can_cancel,
            "can_reserve": can_reserve,
            "can_confirm": can_confirm,
        },
    )


@role_required(User.Role.DONOR)
def create_listing(request):
    # the donor is the logged-in user, never a field of the form
    form = ListingForm(request.POST or None, instance=Listing(donor=request.user))
    if form.is_valid():
        form.save()
        return redirect("listings")
    return render(request, "listings/create_listing.html", {"form": form})
