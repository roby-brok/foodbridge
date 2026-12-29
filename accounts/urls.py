from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    # the food list is the first page for everyone, until the dashboards come in Sprint 3
    path("", RedirectView.as_view(pattern_name="listings"), name="home"),
    path("login/", views.LoginView.as_view(), name="login"),
    path("register/", views.register, name="register"),
]
