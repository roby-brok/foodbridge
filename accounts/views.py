from django.contrib.auth.views import LoginView as DjangoLoginView
from django.shortcuts import render

from .forms import LoginForm


class LoginView(DjangoLoginView):
    authentication_form = LoginForm
    template_name = "accounts/login.html"


def home(request):
    # a simple page to land on, until the team agrees what people see after the login
    return render(request, "accounts/home.html")
