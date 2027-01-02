from django import forms

from .models import Listing


class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ["title", "category", "quantity", "unit", "location", "collection_deadline", "description"]
        labels = {"collection_deadline": "Deadline", "description": "Description (optional)"}
        # a date and time picker, which only understands this format
        widgets = {
            "collection_deadline": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M")
        }
        error_messages = {"quantity": {"min_value": "The quantity must be above 0."}}


class SearchForm(forms.Form):
    """The filters of the food list (FB-06). An empty filter is ignored."""

    text = forms.CharField(label="Search for", required=False)
    category = forms.ChoiceField(choices=[("", "Any category"), *Listing.Category.choices], required=False)
    location = forms.CharField(label="Town or postcode", required=False)
