"""Two small pages that exist only in the tests, until FB-03 and FB-06 bring real ones.

One is a function and one is a class, because role_required must work on both.
"""

from django.http import HttpResponse
from django.urls import include, path
from django.utils.decorators import method_decorator
from django.views import View

from accounts.models import User
from accounts.roles import role_required


@role_required(User.Role.DONOR)
def donor_page(request):
    return HttpResponse("A page for donors")


@method_decorator(role_required(User.Role.RECIPIENT), name="dispatch")
class RecipientPage(View):
    def get(self, request):
        return HttpResponse("A page for recipients")


urlpatterns = [
    path("test/donor/", donor_page),
    path("test/recipient/", RecipientPage.as_view()),
    path("", include("config.urls")),
]
