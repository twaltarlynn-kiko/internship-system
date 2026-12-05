from django import forms

from .models import InternshipRequest


class InternshipRequestForm(forms.ModelForm):
    class Meta:
        model = InternshipRequest
        fields = ("company_name", "position")
        labels = {"company_name": "Company name", "position": "Position"}
