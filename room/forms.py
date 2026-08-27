from django import forms
from .models import Room, RoomType, Floor, Amenity


class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ['room_number', 'floor', 'room_type', 'price_per_night', 'capacity', 'status', 'amenities', 'image', 'description', 'is_active']
        widgets = {
            'amenities': forms.CheckboxSelectMultiple(),
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'room_type' in self.fields:
            self.fields['room_type'].empty_label = 'Select Room Type'
        if 'floor' in self.fields:
            self.fields['floor'].empty_label = 'Select Floor (Optional)'


class RoomTypeForm(forms.ModelForm):
    class Meta:
        model = RoomType
        fields = ['name', 'code', 'base_price', 'max_adults', 'max_children', 'bed_type', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class FloorForm(forms.ModelForm):
    class Meta:
        model = Floor
        fields = ['floor_number', 'name', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2}),
        }


class AmenityForm(forms.ModelForm):
    class Meta:
        model = Amenity
        fields = ['name', 'icon', 'price', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2}),
        }
