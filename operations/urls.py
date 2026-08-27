from django.urls import path
from . import views

urlpatterns = [
    # Housekeeping
    path('housekeeping/', views.HousekeepingListView.as_view(), name='housekeeping_list'),
    path('housekeeping/create/', views.HousekeepingCreateView.as_view(), name='housekeeping_create'),
    path('housekeeping/<int:pk>/edit/', views.HousekeepingUpdateView.as_view(), name='housekeeping_edit'),
    path('housekeeping/<int:pk>/complete/', views.HousekeepingCompleteView.as_view(), name='housekeeping_complete'),

    # Maintenance
    path('maintenance/', views.MaintenanceListView.as_view(), name='maintenance_list'),
    path('maintenance/create/', views.MaintenanceCreateView.as_view(), name='maintenance_create'),
    path('maintenance/<int:pk>/edit/', views.MaintenanceUpdateView.as_view(), name='maintenance_edit'),
    path('maintenance/<int:pk>/resolve/', views.MaintenanceResolveView.as_view(), name='maintenance_resolve'),

    # Services
    path('services/', views.ServiceListView.as_view(), name='service_list'),
    path('services/create/', views.ServiceCreateView.as_view(), name='service_create'),
    path('services/order/<int:reservation_id>/', views.ServiceOrderCreateView.as_view(), name='service_order_create'),

    # Invoices & Billing
    path('invoices/', views.InvoiceListView.as_view(), name='invoice_list'),
    path('invoices/<int:pk>/', views.InvoiceDetailView.as_view(), name='invoice_detail'),
    path('invoices/<int:pk>/print/', views.InvoicePrintView.as_view(), name='invoice_print'),
    path('invoices/<int:invoice_id>/pay/', views.PaymentCreateView.as_view(), name='payment_create'),

    # Staff
    path('staff/', views.StaffListView.as_view(), name='staff_list'),
    path('staff/create/', views.StaffCreateView.as_view(), name='staff_create'),

    # Contact Inquiries
    path('contact/', views.ContactMessageCreateView.as_view(), name='contact_us'),
    path('contact/success/', views.ContactSuccessView.as_view(), name='contact_success'),
    path('inquiries/', views.ContactMessageListView.as_view(), name='inquiry_list'),
    path('inquiries/<int:pk>/', views.ContactMessageDetailView.as_view(), name='inquiry_detail'),

    # Central Task Engine
    path('tasks/', views.CentralTaskListView.as_view(), name='central_task_list'),

    # Inventory & Suppliers
    path('inventory/', views.InventoryListView.as_view(), name='inventory_list'),

    # Night Audit Engine
    path('night-audit/', views.NightAuditView.as_view(), name='night_audit'),

    # Mobile PWAs
    path('mobile/staff/', views.MobileStaffPWAView.as_view(), name='mobile_staff'),
    path('mobile/manager/', views.MobileManagerPWAView.as_view(), name='mobile_manager'),
]

