from django.contrib.auth.forms import AuthenticationForm


class LoginForm(AuthenticationForm):
    # the message from the wireframe: it does not say which of the two was wrong
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Wrong username or password. Please try again.",
    }
