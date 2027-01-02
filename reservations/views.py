from django.conf import settings
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import User
from accounts.roles import role_required
from listings.models import Listing

from .exceptions import (
    CollectionNotConfirmed,
    CollectionTimeRefused,
    FoodNotAvailable,
    NotYourReservation,
    OnlyForCharities,
    OnlyForTheDonor,
    ReservationNotActive,
)
from .forms import ReserveForm
from .models import Reservation
from .repository import DatabaseReservations
from .service import ReservationService


def reservation_service():
    return ReservationService(DatabaseReservations(), clock=timezone.now)


@role_required(User.Role.RECIPIENT)
def reserve(request, listing_pk):
    """A charity reserves the whole listing (FB-07). The rules are in service.py."""
    if not settings.RESERVATIONS_ON:
        raise Http404
    listing = get_object_or_404(Listing.objects.select_related("donor"), pk=listing_pk)
    service = reservation_service()
    form = ReserveForm(request.POST or None)
    try:
        service.check_food(listing, request.user)
        if form.is_valid():
            service.reserve(listing, request.user, form.cleaned_data["collection_time"])
            messages.success(request, "You have reserved this food.")
            return redirect(listing)
    except FoodNotAvailable as refused:
        messages.error(request, str(refused))
        return redirect("listings")
    except CollectionTimeRefused as refused:
        form.add_error("collection_time", str(refused))
    except OnlyForCharities as refused:
        form.add_error(None, str(refused))
    return render(request, "reservations/reserve.html", {"form": form, "listing": listing})


@role_required(User.Role.RECIPIENT)
@require_POST
def cancel(request, pk):
    """The charity or an admin cancels (FB-08), also while the reservations switch is off."""
    reservation = get_object_or_404(Reservation.objects.select_related("listing"), pk=pk)
    try:
        reservation_service().cancel(reservation, request.user)
        messages.success(request, "The reservation is cancelled.")
    except NotYourReservation:
        raise PermissionDenied
    except ReservationNotActive as refused:
        messages.error(request, str(refused))
    return redirect(reservation.listing)


@require_POST
@role_required(User.Role.DONOR)
def confirm_collection(request, listing_pk):
    """The donor confirms that the food was picked up (FB-14). The rules are in service.py."""
    listing = get_object_or_404(Listing, pk=listing_pk)
    try:
        reservation_service().confirm_collection(listing, request.user)
        messages.success(request, "You have confirmed the collection.")
    except OnlyForTheDonor as refused:
        raise PermissionDenied from refused
    except CollectionNotConfirmed as refused:
        messages.error(request, str(refused))
    return redirect(listing)
