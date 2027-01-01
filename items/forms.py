
from django import forms
from .models import LostItem, FoundItem


class LostItemForm(forms.ModelForm):
    class Meta:
        model = LostItem
        fields = [
            "item_name",
            "category",
            "description",
            "lost_location",
            "lost_date"
        ]

        widgets = {
            "lost_date": forms.DateInput(attrs={"type": "date"})
        }


class FoundItemForm(forms.ModelForm):
    class Meta:
        model = FoundItem
        fields = [
            "item_name",
            "category",
            "description",
            "found_location",
            "found_date",
            "photo"
        ]

        widgets = {
            "found_date": forms.DateInput(attrs={"type": "date"})
        }
