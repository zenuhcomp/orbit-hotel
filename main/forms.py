from django import forms
from django.utils import timezone
from .models import Reservation, CheckIn, CheckOut
from room.models import Room


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ['room', 'guest', 'check_in_date', 'check_out_date', 'num_adults', 'num_children', 'special_requests']
        widgets = {
            'check_in_date': forms.DateInput(attrs={'type': 'date'}),
            'check_out_date': forms.DateInput(attrs={'type': 'date'}),
            'special_requests': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Late check-in, dietary preferences, extra pillows, etc.'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'room' in self.fields:
            self.fields['room'].queryset = Room.objects.filter(is_active=True).select_related('room_type', 'floor')

    def clean(self):
        cleaned_data = super().clean()
        room = cleaned_data.get('room')
        check_in_date = cleaned_data.get('check_in_date')
        check_out_date = cleaned_data.get('check_out_date')
        num_adults = cleaned_data.get('num_adults', 1)
        num_children = cleaned_data.get('num_children', 0)

        if check_in_date and check_out_date:
            today = timezone.localdate() if hasattr(timezone, 'localdate') else timezone.now().date()
            if check_in_date < today:
                self.add_error('check_in_date', "Check-in date cannot be in the past.")

            if check_out_date <= check_in_date:
                self.add_error('check_out_date', "Check-out date must be strictly after the check-in date.")

            if room:
                total_guests = num_adults + num_children
                max_capacity = room.capacity or (room.room_type.max_adults + room.room_type.max_children)
                if total_guests > max_capacity:
                    self.add_error('num_adults', f"Selected room capacity is {max_capacity} guests (you selected {total_guests}).")

                # Check conflict
                if not room.is_available_for_dates(check_in_date, check_out_date, exclude_reservation_id=self.instance.pk):
                    self.add_error('room', f"Room {room.room_number} is already booked for all or part of the selected dates ({check_in_date} to {check_out_date}).")

        return cleaned_data


class CheckInForm(forms.ModelForm):
    class Meta:
        model = CheckIn
        fields = ['keycard_number', 'initial_deposit', 'notes']
        widgets = {
            'keycard_number': forms.TextInput(attrs={'placeholder': 'e.g. CARD-101-A'}),
            'notes': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Check-in luggage or arrival notes'}),
        }


class CheckOutForm(forms.ModelForm):
    class Meta:
        model = CheckOut
        fields = ['actual_stay_days', 'damage_incidentals', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Checkout remarks / room inspection notes'}),
        }
