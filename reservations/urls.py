from django.urls import path

from . import views

urlpatterns = [
    path("listings/<int:listing_pk>/reserve/", views.reserve, name="reserve"),
    path("reservations/<int:pk>/cancel/", views.cancel, name="cancel_reservation"),
    path("listings/<int:listing_pk>/confirm/", views.confirm_collection, name="confirm_collection"),
]
