from django.contrib import admin
from .models import Reservation, CheckIn, CheckOut


class CheckInInline(admin.StackedInline):
    model = CheckIn
    extra = 0


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['id', 'room', 'guest', 'check_in_date', 'check_out_date', 'status', 'estimated_total']
    list_filter = ['status', 'check_in_date', 'check_out_date']
    search_fields = ['guest__first_name', 'guest__last_name', 'room__room_number']
    inlines = [CheckInInline]


@admin.register(CheckIn)
class CheckInAdmin(admin.ModelAdmin):
    list_display = ['id', 'reservation', 'check_in_time', 'keycard_number', 'receptionist']


@admin.register(CheckOut)
class CheckOutAdmin(admin.ModelAdmin):
    list_display = ['id', 'check_in', 'check_out_time', 'actual_stay_days', 'damage_incidentals', 'receptionist']
