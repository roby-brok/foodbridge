from django import forms


class ReserveForm(forms.Form):
    # a date and time picker, which only understands this format
    collection_time = forms.DateTimeField(
        help_text="Before the deadline, UK time",
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
    )
