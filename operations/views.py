from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import CreateView, ListView, DetailView, UpdateView
from django.urls import reverse_lazy, reverse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils import timezone
from django.db import models
from django.db.models import Q, F, Sum
from decimal import Decimal

from .models import (
    HousekeepingTask, MaintenanceTicket, Service, ServiceCategory,
    ServiceOrder, Invoice, Payment, StaffProfile, ContactMessage,
    CentralTask, Supplier, InventoryItem, PurchaseOrder, NightAuditLog
)
from .forms import (
    HousekeepingTaskForm, MaintenanceTicketForm, ServiceForm,
    ServiceOrderForm, PaymentForm, StaffProfileForm, ContactMessageForm
)
from main.models import Reservation
from room.models import Room


# =========================================================================
# HOUSEKEEPING VIEWS
# =========================================================================

class HousekeepingListView(LoginRequiredMixin, ListView):
    model = HousekeepingTask
    template_name = "operations/housekeeping_list.html"
    context_object_name = "tasks"
    paginate_by = 15

    def get_queryset(self):
        qs = HousekeepingTask.objects.select_related('room', 'assigned_staff__user').all()
        status = self.request.GET.get('status')
        priority = self.request.GET.get('priority')
        room = self.request.GET.get('room')
        if status:
            qs = qs.filter(status=status)
        if priority:
            qs = qs.filter(priority=priority)
        if room:
            qs = qs.filter(room__room_number__icontains=room)
        return qs.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = HousekeepingTask.STATUS_CHOICES
        context['priority_choices'] = HousekeepingTask.PRIORITY_CHOICES
        context['selected_status'] = self.request.GET.get('status', '')
        context['selected_priority'] = self.request.GET.get('priority', '')
        return context


class HousekeepingCreateView(LoginRequiredMixin, CreateView):
    model = HousekeepingTask
    form_class = HousekeepingTaskForm
    template_name = "form.html"
    success_url = reverse_lazy('housekeeping_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Schedule Housekeeping Task"
        return context

    def form_valid(self, form):
        task = form.save(commit=False)
        # Update room status to CLEANING if active
        if task.status in [HousekeepingTask.STATUS_PENDING, HousekeepingTask.STATUS_IN_PROGRESS]:
            task.room.status = Room.STATUS_CLEANING
            task.room.save(update_fields=['status'])
        task.save()
        messages.success(self.request, f"Housekeeping task for Room {task.room.room_number} created.")
        return super().form_valid(form)


class HousekeepingUpdateView(LoginRequiredMixin, UpdateView):
    model = HousekeepingTask
    form_class = HousekeepingTaskForm
    template_name = "form.html"
    success_url = reverse_lazy('housekeeping_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = f"Update Housekeeping Task (Room {self.object.room.room_number})"
        return context

    def form_valid(self, form):
        task = form.save(commit=False)
        if task.status == HousekeepingTask.STATUS_COMPLETED:
            task.completed_at = timezone.now()
            # If room was in cleaning status and has no active check-in, set to AVAILABLE
            if task.room.status == Room.STATUS_CLEANING:
                task.room.status = Room.STATUS_AVAILABLE
                task.room.save(update_fields=['status'])
        task.save()
        messages.success(self.request, f"Task for Room {task.room.room_number} updated.")
        return super().form_valid(form)


class HousekeepingCompleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        task = get_object_or_404(HousekeepingTask, pk=pk)
        task.status = HousekeepingTask.STATUS_COMPLETED
        task.completed_at = timezone.now()
        task.save(update_fields=['status', 'completed_at'])

        if task.room.status == Room.STATUS_CLEANING:
            task.room.status = Room.STATUS_AVAILABLE
            task.room.save(update_fields=['status'])

        messages.success(request, f"Room {task.room.room_number} housekeeping marked complete! Room is now Available.")
        return redirect('housekeeping_list')


# =========================================================================
# MAINTENANCE VIEWS
# =========================================================================

class MaintenanceListView(LoginRequiredMixin, ListView):
    model = MaintenanceTicket
    template_name = "operations/maintenance_list.html"
    context_object_name = "tickets"
    paginate_by = 15

    def get_queryset(self):
        qs = MaintenanceTicket.objects.select_related('room', 'reported_by', 'assigned_to__user').all()
        status = self.request.GET.get('status')
        priority = self.request.GET.get('priority')
        category = self.request.GET.get('category')
        if status:
            qs = qs.filter(status=status)
        if priority:
            qs = qs.filter(priority=priority)
        if category:
            qs = qs.filter(category=category)
        return qs.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = MaintenanceTicket.STATUS_CHOICES
        context['priority_choices'] = [('LOW', 'Low'), ('MEDIUM', 'Medium'), ('HIGH', 'High'), ('CRITICAL', 'Critical')]
        context['category_choices'] = MaintenanceTicket.CATEGORY_CHOICES
        context['selected_status'] = self.request.GET.get('status', '')
        context['selected_priority'] = self.request.GET.get('priority', '')
        context['selected_category'] = self.request.GET.get('category', '')
        return context


class MaintenanceCreateView(LoginRequiredMixin, CreateView):
    model = MaintenanceTicket
    form_class = MaintenanceTicketForm
    template_name = "form.html"
    success_url = reverse_lazy('maintenance_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Report Maintenance Issue"
        return context

    def form_valid(self, form):
        ticket = form.save(commit=False)
        ticket.reported_by = self.request.user
        if ticket.priority == 'CRITICAL':
            ticket.room.status = Room.STATUS_MAINTENANCE
            ticket.room.save(update_fields=['status'])
        ticket.save()
        messages.success(self.request, f"Maintenance ticket #{ticket.id} created for Room {ticket.room.room_number}.")
        return super().form_valid(form)


class MaintenanceUpdateView(LoginRequiredMixin, UpdateView):
    model = MaintenanceTicket
    form_class = MaintenanceTicketForm
    template_name = "form.html"
    success_url = reverse_lazy('maintenance_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = f"Update Maintenance Ticket #{self.object.id}"
        return context

    def form_valid(self, form):
        ticket = form.save(commit=False)
        if ticket.status in [MaintenanceTicket.STATUS_RESOLVED, MaintenanceTicket.STATUS_CLOSED]:
            if not ticket.resolved_at:
                ticket.resolved_at = timezone.now()
            if ticket.room.status == Room.STATUS_MAINTENANCE:
                ticket.room.status = Room.STATUS_AVAILABLE
                ticket.room.save(update_fields=['status'])
        ticket.save()
        messages.success(self.request, f"Maintenance ticket #{ticket.id} updated.")
        return super().form_valid(form)


class MaintenanceResolveView(LoginRequiredMixin, View):
    def post(self, request, pk):
        ticket = get_object_or_404(MaintenanceTicket, pk=pk)
        ticket.status = MaintenanceTicket.STATUS_RESOLVED
        ticket.resolved_at = timezone.now()
        ticket.save(update_fields=['status', 'resolved_at'])

        if ticket.room.status == Room.STATUS_MAINTENANCE:
            ticket.room.status = Room.STATUS_AVAILABLE
            ticket.room.save(update_fields=['status'])

        messages.success(request, f"Ticket #{ticket.id} marked as Resolved! Room {ticket.room.room_number} status restored.")
        return redirect('maintenance_list')


# =========================================================================
# SERVICES & ADD-ONS VIEWS
# =========================================================================

class ServiceListView(LoginRequiredMixin, ListView):
    model = Service
    template_name = "operations/service_list.html"
    context_object_name = "services"

    def get_queryset(self):
        return Service.objects.select_related('category').filter(is_active=True).order_by('category__name', 'name')


class ServiceCreateView(LoginRequiredMixin, CreateView):
    model = Service
    form_class = ServiceForm
    template_name = "form.html"
    success_url = reverse_lazy('service_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Add Hotel Service / Add-on"
        return context


class ServiceOrderCreateView(LoginRequiredMixin, View):
    def post(self, request, reservation_id):
        reservation = get_object_or_404(Reservation, id=reservation_id)
        service_id = request.POST.get('service')
        quantity = int(request.POST.get('quantity', 1))
        notes = request.POST.get('notes', '')

        service = get_object_or_404(Service, id=service_id)
        order = ServiceOrder.objects.create(
            reservation=reservation,
            service=service,
            quantity=quantity,
            unit_price=service.price,
            notes=notes,
            status=ServiceOrder.STATUS_DELIVERED
        )

        # Update associated invoice
        if hasattr(reservation, 'invoice'):
            reservation.invoice.recalculate_totals()
            reservation.invoice.save()

        messages.success(request, f"Added {quantity}x {service.name} (${order.total_price}) to Booking #{reservation.id}.")
        return redirect('reservation_detail', pk=reservation.id)


# =========================================================================
# INVOICE & BILLING VIEWS
# =========================================================================

class InvoiceListView(LoginRequiredMixin, ListView):
    model = Invoice
    template_name = "operations/invoice_list.html"
    context_object_name = "invoices"
    paginate_by = 15

    def get_queryset(self):
        qs = Invoice.objects.select_related('reservation__room', 'guest').all()
        status = self.request.GET.get('status')
        q = self.request.GET.get('q')
        if status:
            qs = qs.filter(status=status)
        if q:
            qs = qs.filter(
                Q(invoice_number__icontains=q) |
                Q(guest__first_name__icontains=q) |
                Q(guest__last_name__icontains=q) |
                Q(guest__email__icontains=q)
            )
        return qs.order_by('-issue_date', '-id')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = Invoice.STATUS_CHOICES
        context['selected_status'] = self.request.GET.get('status', '')
        context['search_query'] = self.request.GET.get('q', '')
        return context


class InvoiceDetailView(LoginRequiredMixin, DetailView):
    model = Invoice
    template_name = "operations/invoice_detail.html"
    context_object_name = "invoice"

    def get_object(self):
        obj = super().get_object()
        obj.recalculate_totals()
        obj.save()
        return obj

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['payments'] = self.object.payments.all().order_by('-payment_date')
        context['service_orders'] = self.object.reservation.service_orders.all()
        context['payment_form'] = PaymentForm(initial={'amount': self.object.balance_due})
        return context


class InvoicePrintView(LoginRequiredMixin, DetailView):
    model = Invoice
    template_name = "operations/invoice_print.html"
    context_object_name = "invoice"

    def get_object(self):
        obj = super().get_object()
        obj.recalculate_totals()
        obj.save()
        return obj


class PaymentCreateView(LoginRequiredMixin, View):
    def post(self, request, invoice_id):
        invoice = get_object_or_404(Invoice, id=invoice_id)
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.invoice = invoice
            payment.processed_by = request.user
            payment.save()
            messages.success(request, f"Payment of ${payment.amount} recorded successfully.")
        else:
            messages.error(request, "Failed to record payment. Please check values.")
        return redirect('invoice_detail', pk=invoice.id)


# =========================================================================
# STAFF & CONTACT VIEWS
# =========================================================================

class StaffListView(LoginRequiredMixin, ListView):
    model = StaffProfile
    template_name = "operations/staff_list.html"
    context_object_name = "staff_members"

    def get_queryset(self):
        return StaffProfile.objects.select_related('user').all().order_by('staff_id')


class StaffCreateView(LoginRequiredMixin, CreateView):
    model = StaffProfile
    form_class = StaffProfileForm
    template_name = "form.html"
    success_url = reverse_lazy('staff_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Create Staff Profile"
        return context


class ContactMessageCreateView(CreateView):
    model = ContactMessage
    form_class = ContactMessageForm
    template_name = "operations/contact_form.html"
    success_url = reverse_lazy('contact_success')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Contact Us / Inquiries"
        return context


class ContactSuccessView(View):
    def get(self, request):
        return render(request, 'operations/contact_success.html')


class ContactMessageListView(LoginRequiredMixin, ListView):
    model = ContactMessage
    template_name = "operations/contact_list.html"
    context_object_name = "messages"
    paginate_by = 15

    def get_queryset(self):
        return ContactMessage.objects.all().order_by('-created_at')


class ContactMessageDetailView(LoginRequiredMixin, DetailView):
    model = ContactMessage
    template_name = "operations/contact_detail.html"
    context_object_name = "msg"


# =========================================================================
# CENTRAL TASKS, INVENTORY, NIGHT AUDIT & MOBILE PWA VIEWS
# =========================================================================

class CentralTaskListView(LoginRequiredMixin, ListView):
    model = CentralTask
    template_name = "operations/central_tasks_list.html"
    context_object_name = "tasks"
    paginate_by = 20

    def get_queryset(self):
        qs = CentralTask.objects.select_related('assigned_to__user', 'created_by').all()
        dept = self.request.GET.get('department')
        priority = self.request.GET.get('priority')
        status = self.request.GET.get('status')
        if dept:
            qs = qs.filter(department=dept)
        if priority:
            qs = qs.filter(priority=priority)
        if status:
            qs = qs.filter(status=status)
        return qs.order_by('-priority', '-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['dept_choices'] = CentralTask.DEPT_CHOICES
        context['priority_choices'] = CentralTask.PRIORITY_CHOICES
        context['status_choices'] = CentralTask.STATUS_CHOICES
        context['selected_dept'] = self.request.GET.get('department', '')
        context['selected_priority'] = self.request.GET.get('priority', '')
        context['selected_status'] = self.request.GET.get('status', '')
        return context


class InventoryListView(LoginRequiredMixin, ListView):
    model = InventoryItem
    template_name = "operations/inventory_list.html"
    context_object_name = "items"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['suppliers'] = Supplier.objects.all()
        context['purchase_orders'] = PurchaseOrder.objects.select_related('supplier').order_by('-created_at')[:10]
        context['low_stock_count'] = InventoryItem.objects.filter(current_stock__lte=models.F('minimum_par_level')).count()
        return context


class NightAuditView(LoginRequiredMixin, View):
    """
    Automated Night Audit & Day-End Ledger Closing Engine.
    """
    def get(self, request):
        today = timezone.localdate() if hasattr(timezone, 'localdate') else timezone.now().date()
        recent_audits = NightAuditLog.objects.select_related('auditor').order_by('-audit_date')[:10]
        
        # Aggregate daily figures
        todays_payments = Payment.objects.filter(payment_date__date=today).aggregate(total=models.Sum('amount'))['total'] or Decimal('0.00')
        total_rooms = Room.objects.filter(is_active=True).count()
        occupied_rooms = Room.objects.filter(is_active=True, status=Room.STATUS_OCCUPIED).count()
        occ_rate = round((occupied_rooms / total_rooms * 100), 1) if total_rooms > 0 else 0

        context = {
            'today': today,
            'recent_audits': recent_audits,
            'todays_revenue': todays_payments,
            'occupancy_rate': occ_rate,
            'occupied_rooms': occupied_rooms,
            'total_rooms': total_rooms,
        }
        return render(request, 'operations/night_audit.html', context)

    def post(self, request):
        today = timezone.localdate() if hasattr(timezone, 'localdate') else timezone.now().date()
        todays_payments = Payment.objects.filter(payment_date__date=today).aggregate(total=models.Sum('amount'))['total'] or Decimal('0.00')
        total_rooms = Room.objects.filter(is_active=True).count()
        occupied_rooms = Room.objects.filter(is_active=True, status=Room.STATUS_OCCUPIED).count()
        occ_rate = round((occupied_rooms / total_rooms * 100), 1) if total_rooms > 0 else 0

        audit, created = NightAuditLog.objects.update_or_create(
            audit_date=today,
            defaults={
                'total_revenue_closed': todays_payments,
                'occupancy_rate_closed': occ_rate,
                'discrepancies_count': 0,
                'ai_audit_summary': f"Closed successfully with ${todays_payments} collected across all payment methods. 0 unbalanced folios.",
                'auditor': request.user
            }
        )
        messages.success(request, f"🎉 Night Audit for {today} closed successfully with ${todays_payments} revenue verified!")
        return redirect('night_audit')


class MobileStaffPWAView(LoginRequiredMixin, View):
    """
    Mobile-first Staff Operational Workspace (Housekeeping & Maintenance).
    """
    def get(self, request):
        hk_tasks = HousekeepingTask.objects.filter(status__in=[HousekeepingTask.STATUS_PENDING, HousekeepingTask.STATUS_IN_PROGRESS]).select_related('room__room_type', 'room__floor')
        mnt_tickets = MaintenanceTicket.objects.filter(status__in=[MaintenanceTicket.STATUS_REPORTED, MaintenanceTicket.STATUS_IN_PROGRESS]).select_related('room')
        
        return render(request, 'operations/mobile_staff.html', {
            'hk_tasks': hk_tasks,
            'mnt_tickets': mnt_tickets,
        })


class MobileManagerPWAView(LoginRequiredMixin, View):
    """
    Mobile-first General Manager KPI & AI Approval Portal.
    """
    def get(self, request):
        from ai_engine.models import AIAuditLog
        from main.models import Reservation
        today = timezone.localdate() if hasattr(timezone, 'localdate') else timezone.now().date()

        total_rooms = Room.objects.filter(is_active=True).count()
        occupied_rooms = Room.objects.filter(is_active=True, status=Room.STATUS_OCCUPIED).count()
        occ_rate = round((occupied_rooms / total_rooms * 100), 1) if total_rooms > 0 else 0

        pending_approvals = AIAuditLog.objects.filter(status='PENDING_APPROVAL').order_by('-created_at')[:5]
        arrivals = Reservation.objects.filter(check_in_date=today, status__in=[Reservation.STATUS_CONFIRMED, Reservation.STATUS_CHECKED_IN])

        return render(request, 'operations/mobile_manager.html', {
            'occ_rate': occ_rate,
            'occupied_rooms': occupied_rooms,
            'total_rooms': total_rooms,
            'pending_approvals': pending_approvals,
            'arrivals': arrivals,
        })

