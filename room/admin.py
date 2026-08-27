from django.contrib import admin
from .models import Room, RoomType, Floor, Amenity


@admin.register(Floor)
class FloorAdmin(admin.ModelAdmin):
    list_display = ['floor_number', 'name', 'description']
    ordering = ['floor_number']


@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'icon', 'description']
    search_fields = ['name']


@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'base_price', 'max_adults', 'max_children', 'bed_type']
    search_fields = ['name', 'code']


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['room_number', 'room_type', 'floor', 'price_per_night', 'status', 'is_active']
    list_filter = ['status', 'room_type', 'floor', 'is_active']
    search_fields = ['room_number', 'description']
    filter_horizontal = ['amenities']
