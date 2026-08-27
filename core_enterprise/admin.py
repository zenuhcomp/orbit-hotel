from django.contrib import admin
from .models import HotelGroup, Property, ClusterOrWing, DynamicRatePlan, PropertyFacility


@admin.register(HotelGroup)
class HotelGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'corporate_code', 'hq_country', 'base_currency', 'created_at')
    search_fields = ('name', 'corporate_code')


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'property_type', 'group', 'city', 'country', 'currency', 'is_active')
    list_filter = ('property_type', 'is_active', 'group')
    search_fields = ('name', 'code', 'city', 'country')


@admin.register(ClusterOrWing)
class ClusterOrWingAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'property')
    list_filter = ('property',)
    search_fields = ('name', 'code')


@admin.register(DynamicRatePlan)
class DynamicRatePlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'property', 'room_type', 'start_date', 'end_date', 'multiplier', 'override_price', 'ai_generated')
    list_filter = ('property', 'ai_generated', 'is_closed_to_arrival')
    search_fields = ('name', 'room_type__name')


@admin.register(PropertyFacility)
class PropertyFacilityAdmin(admin.ModelAdmin):
    list_display = ('name', 'property', 'facility_type', 'is_operational')
    list_filter = ('property', 'facility_type', 'is_operational')
