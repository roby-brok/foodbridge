from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.decorators import login_not_required
from django.contrib.auth.views import LoginView as DjangoLoginView
from django.shortcuts import redirect, render

from .forms import LoginForm, RegistrationForm


class LoginView(DjangoLoginView):
    authentication_form = LoginForm
    template_name = "accounts/login.html"


@login_not_required
def register(request):
    """A new organisation makes its account and is logged in straight away (FB-01)."""
    form = RegistrationForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect(settings.LOGIN_REDIRECT_URL)
    return render(request, "accounts/register.html", {"form": form})
