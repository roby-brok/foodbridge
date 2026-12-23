from django.urls import path

from . import views

urlpatterns = [
    path("listings/<int:pk>/", views.show_listing, name="listing"),
]
