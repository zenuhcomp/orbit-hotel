from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import CreateView, UpdateView, ListView, DetailView
from django.urls import reverse_lazy, reverse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Sum
from decimal import Decimal
import math

from .models import Reservation, CheckIn, CheckOut
from .forms import ReservationForm, CheckInForm, CheckOutForm
from room.models import Room, RoomType, Floor
from guest.models import Guest
from operations.models import (
    HousekeepingTask, MaintenanceTicket, Service, ServiceOrder,
    Invoice, Payment, ContactMessage
)


class DashboardView(LoginRequiredMixin, View):
    def get(self, request):
        today = timezone.localdate() if hasattr(timezone, 'localdate') else timezone.now().date()
        
        # Room metrics
        total_rooms = Room.objects.filter(is_active=True).count()
        available_rooms = Room.objects.filter(is_active=True, status=Room.STATUS_AVAILABLE).count()
        occupied_rooms = Room.objects.filter(is_active=True, status=Room.STATUS_OCCUPIED).count()
        cleaning_rooms = Room.objects.filter(is_active=True, status=Room.STATUS_CLEANING).count()
        maintenance_rooms = Room.objects.filter(is_active=True, status__in=[Room.STATUS_MAINTENANCE, Room.STATUS_OUT_OF_ORDER]).count()
        
        occupancy_rate = round((occupied_rooms / total_rooms * 100), 1) if total_rooms > 0 else 0

        # Guest & Booking metrics
        total_guests = Guest.objects.count()
        total_reservations = Reservation.objects.count()
        active_stays = Reservation.objects.filter(status=Reservation.STATUS_CHECKED_IN).count()
        
        todays_checkins = Reservation.objects.filter(
            check_in_date=today,
            status__in=[Reservation.STATUS_CONFIRMED, Reservation.STATUS_CHECKED_IN]
        ).select_related('guest', 'room')

        todays_checkouts = Reservation.objects.filter(
            check_out_date=today,
            status=Reservation.STATUS_CHECKED_IN
        ).select_related('guest', 'room')

        # Financial metrics
        total_revenue = Payment.objects.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        pending_invoices = Invoice.objects.filter(status__in=[Invoice.STATUS_UNPAID, Invoice.STATUS_PARTIAL])
        pending_balance = sum([inv.balance_due for inv in pending_invoices]) if pending_invoices else Decimal('0.00')

        # Operational alerts
        pending_housekeeping = HousekeepingTask.objects.filter(status__in=[HousekeepingTask.STATUS_PENDING, HousekeepingTask.STATUS_IN_PROGRESS]).count()
        open_maintenance = MaintenanceTicket.objects.filter(status__in=[MaintenanceTicket.STATUS_REPORTED, MaintenanceTicket.STATUS_IN_PROGRESS]).count()
        new_inquiries = ContactMessage.objects.filter(status=ContactMessage.STATUS_NEW).count()

        recent_reservations = Reservation.objects.select_related('room', 'guest').order_by('-id')[:6]

        context = {
            'today': today,
            'total_rooms': total_rooms,
            'available_rooms': available_rooms,
            'occupied_rooms': occupied_rooms,
            'cleaning_rooms': cleaning_rooms,
            'maintenance_rooms': maintenance_rooms,
            'occupancy_rate': occupancy_rate,
            'total_guests': total_guests,
            'total_reservations': total_reservations,
            'active_stays': active_stays,
            'todays_checkins': todays_checkins,
            'todays_checkouts': todays_checkouts,
            'total_revenue': total_revenue,
            'pending_balance': pending_balance,
            'pending_housekeeping': pending_housekeeping,
            'open_maintenance': open_maintenance,
            'new_inquiries': new_inquiries,
            'recent_reservations': recent_reservations,
        }
        return render(request, 'main/dashboard.html', context)


class ReservationListView(LoginRequiredMixin, ListView):
    model = Reservation
    paginate_by = 12
    context_object_name = "reservations"
    template_name = "main/reservation_list.html"

    def get_queryset(self):
        qs = Reservation.objects.select_related('room', 'guest').all()
        status = self.request.GET.get('status')
        room = self.request.GET.get('room')
        q = self.request.GET.get('q')

        if status:
            qs = qs.filter(status=status)
        if room:
            qs = qs.filter(room__room_number__icontains=room)
        if q:
            qs = qs.filter(
                Q(guest__first_name__icontains=q) |
                Q(guest__last_name__icontains=q) |
                Q(guest__email__icontains=q) |
                Q(guest__phone_number__icontains=q) |
                Q(room__room_number__icontains=q)
            )

        return qs.order_by('-check_in_date', '-id')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = Reservation.STATUS_CHOICES
        context['selected_status'] = self.request.GET.get('status', '')
        context['search_query'] = self.request.GET.get('q', '')
        return context


class ReservationDetailView(LoginRequiredMixin, DetailView):
    model = Reservation
    template_name = "main/reservation_detail.html"
    context_object_name = "reservation"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['services'] = Service.objects.filter(is_active=True)
        context['service_orders'] = self.object.service_orders.select_related('service').all()
        context['check_in_form'] = CheckInForm()
        context['check_out_form'] = CheckOutForm()
        return context


class ReservationCreateView(LoginRequiredMixin, CreateView):
    model = Reservation
    form_class = ReservationForm
    template_name = "form.html"

    def get_initial(self):
        initial = super().get_initial()
        guest_id = self.request.GET.get('guest_id')
        room_id = self.request.GET.get('room_id')
        if guest_id:
            initial['guest'] = guest_id
        if room_id:
            initial['room'] = room_id
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Create New Reservation"
        return context

    def form_valid(self, form):
        reservation = form.save(commit=False)
        reservation.created_by = self.request.user
        reservation.save()

        # Create Invoice
        invoice, created = Invoice.objects.get_or_create(
            reservation=reservation,
            defaults={
                'guest': reservation.guest,
                'due_date': reservation.check_out_date,
            }
        )
        invoice.recalculate_totals()
        invoice.save()

        messages.success(self.request, f"Reservation #{reservation.id} for Room {reservation.room.room_number} created successfully.")
        return redirect('reservation_detail', pk=reservation.id)


class ReservationUpdateView(LoginRequiredMixin, UpdateView):
    model = Reservation
    form_class = ReservationForm
    template_name = "form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = f"Update Reservation #{self.object.id}"
        return context

    def form_valid(self, form):
        reservation = form.save()
        if hasattr(reservation, 'invoice'):
            reservation.invoice.recalculate_totals()
            reservation.invoice.save()
        messages.success(self.request, f"Reservation #{reservation.id} updated.")
        return redirect('reservation_detail', pk=reservation.id)


class ReservationCancelView(LoginRequiredMixin, View):
    def post(self, request, pk):
        reservation = get_object_or_404(Reservation, pk=pk)
        reservation.status = Reservation.STATUS_CANCELLED
        reservation.save(update_fields=['status'])

        # Free room status if it was reserved
        if reservation.room.status == Room.STATUS_BOOKED:
            reservation.room.status = Room.STATUS_AVAILABLE
            reservation.room.save(update_fields=['status'])

        if hasattr(reservation, 'invoice'):
            reservation.invoice.status = Invoice.STATUS_REFUNDED
            reservation.invoice.save(update_fields=['status'])

        messages.warning(request, f"Reservation #{reservation.id} has been cancelled.")
        return redirect('reservation_detail', pk=reservation.id)


class CheckInView(LoginRequiredMixin, View):
    def post(self, request, pk):
        reservation = get_object_or_404(Reservation, pk=pk)
        if not reservation.can_check_in():
            messages.error(request, "This reservation cannot be checked in.")
            return redirect('reservation_detail', pk=reservation.id)

        form = CheckInForm(request.POST)
        if form.is_valid():
            check_in = form.save(commit=False)
            check_in.reservation = reservation
            check_in.receptionist = request.user
            check_in.save()

            messages.success(request, f"Guest {reservation.guest.get_full_name()} checked into Room {reservation.room.room_number} successfully!")
        else:
            messages.error(request, "Error processing check-in. Please check form data.")
        
        return redirect('reservation_detail', pk=reservation.id)


class CheckOutView(LoginRequiredMixin, View):
    def post(self, request, pk):
        reservation = get_object_or_404(Reservation, pk=pk)
        if not reservation.can_check_out():
            messages.error(request, "This reservation cannot be checked out.")
            return redirect('reservation_detail', pk=reservation.id)

        check_in = reservation.check_in_record
        form = CheckOutForm(request.POST)
        if form.is_valid():
            check_out = form.save(commit=False)
            check_out.check_in = check_in
            check_out.receptionist = request.user
            check_out.save()

            messages.success(request, f"Guest {reservation.guest.get_full_name()} successfully checked out from Room {reservation.room.room_number}. Room scheduled for Housekeeping!")
        else:
            messages.error(request, "Error processing check-out.")
        
        return redirect('reservation_detail', pk=reservation.id)


class Moddview(View):
    def get(self, request):
        return render(request, 'main/modd.html')
