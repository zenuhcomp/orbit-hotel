from django import forms
from .models import Guest


class GuestForm(forms.ModelForm):
    class Meta:
        model = Guest
        fields = [
            'title', 'first_name', 'last_name', 'email', 'phone_number',
            'id_type', 'government_id', 'nationality', 'date_of_birth',
            'address', 'city', 'country', 'vip_status', 'notes'
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.TextInput(attrs={'placeholder': 'Street Address'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Guest preferences, dietary restrictions, special requirements'}),
        }
