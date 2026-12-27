from django.urls import path

from . import views

urlpatterns = [
    path("listings/", views.show_listings, name="listings"),
    path("listings/create/", views.create_listing, name="create_listing"),
    path("listings/<int:pk>/", views.show_listing, name="listing"),
]
