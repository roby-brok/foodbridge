from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User


class LoginForm(AuthenticationForm):
    # the message from the wireframe: it does not say which of the two was wrong
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Wrong username or password. Please try again.",
    }


class RegistrationForm(UserCreationForm):
    """A new account for a donor or a charity (FB-01). Django's form hashes and checks the password."""

    # no Admin here, so the form also refuses a forged request for it
    role = forms.ChoiceField(
        choices=[("", "Choose a role")]
        + [(role.value, role.label) for role in (User.Role.DONOR, User.Role.RECIPIENT)],
        help_text="Donors offer surplus food. Recipients are charities that collect it.",
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["username", "organisation", "email", "role"]
        # the browser can fill these in
        widgets = {
            "organisation": forms.TextInput(attrs={"autocomplete": "organization"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # the model allows these to be empty, for FoodBridge staff
        self.fields["organisation"].required = True
        self.fields["email"].required = True
