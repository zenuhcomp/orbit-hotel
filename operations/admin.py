from django.contrib import admin
from .models import (
    StaffProfile, HousekeepingTask, MaintenanceTicket,
    ServiceCategory, Service, ServiceOrder, Invoice, Payment, ContactMessage
)


@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):
    list_display = ['staff_id', 'user', 'role', 'department', 'phone_number', 'is_active']
    list_filter = ['role', 'department', 'is_active']
    search_fields = ['staff_id', 'user__username', 'user__first_name', 'user__last_name']


@admin.register(HousekeepingTask)
class HousekeepingTaskAdmin(admin.ModelAdmin):
    list_display = ['room', 'task_type', 'priority', 'status', 'assigned_staff', 'scheduled_date', 'completed_at']
    list_filter = ['status', 'priority', 'task_type']
    search_fields = ['room__room_number', 'notes']


@admin.register(MaintenanceTicket)
class MaintenanceTicketAdmin(admin.ModelAdmin):
    list_display = ['id', 'room', 'title', 'category', 'priority', 'status', 'assigned_to', 'created_at']
    list_filter = ['status', 'priority', 'category']
    search_fields = ['title', 'description', 'room__room_number']


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'unit_type', 'is_active']
    list_filter = ['category', 'unit_type', 'is_active']
    search_fields = ['name', 'description']


@admin.register(ServiceOrder)
class ServiceOrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'reservation', 'service', 'quantity', 'total_price', 'status', 'ordered_at']
    list_filter = ['status', 'ordered_at']


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'guest', 'reservation', 'issue_date', 'total_amount', 'paid_amount', 'balance_due', 'status']
    list_filter = ['status', 'issue_date']
    search_fields = ['invoice_number', 'guest__first_name', 'guest__last_name']
    inlines = [PaymentInline]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'invoice', 'payment_date', 'amount', 'payment_method', 'transaction_id']
    list_filter = ['payment_method', 'payment_date']


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name', 'email', 'subject', 'message']
