from django.contrib.auth.decorators import login_not_required
from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", views.LoginView.as_view(), name="login"),
    # without this mark, a second press would ask for a login first and then come back to log out
    path("logout/", login_not_required(LogoutView.as_view()), name="logout"),
]
