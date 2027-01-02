from django.urls import path

from . import views

urlpatterns = [
    path("listings/<int:listing_pk>/reserve/", views.reserve, name="reserve"),
    path("listings/<int:listing_pk>/confirm/", views.confirm_collection, name="confirm_collection"),
]
