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
