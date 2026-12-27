from django.contrib.auth.views import LoginView as DjangoLoginView

from .forms import LoginForm


class LoginView(DjangoLoginView):
    authentication_form = LoginForm
    template_name = "accounts/login.html"
