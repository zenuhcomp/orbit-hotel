from django.contrib import admin
from .models import Guest


@admin.register(Guest)
class GuestAdmin(admin.ModelAdmin):
    list_display = ['get_full_name', 'email', 'phone_number', 'id_type', 'government_id', 'nationality', 'vip_status']
    list_filter = ['vip_status', 'id_type', 'nationality']
    search_fields = ['first_name', 'last_name', 'email', 'phone_number', 'government_id']
