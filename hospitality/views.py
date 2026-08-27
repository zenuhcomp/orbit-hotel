from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse_lazy
from decimal import Decimal

from .models import (
    LoyaltyAccount, LoyaltyTransaction, RestaurantTable,
    MenuItem, DiningOrder, EventSpace, EventBooking,
    GuestPreference, GuestSentimentRecord
)
from guest.models import Guest
from main.models import Reservation
from operations.models import Invoice


class DiningTableView(LoginRequiredMixin, View):
    """
    F&B POS & Table Management Workspace.
    """
    def get(self, request):
        tables = RestaurantTable.objects.all().order_by('table_number')
        menu_items = MenuItem.objects.filter(is_available=True).order_by('category', 'name')
        active_orders = DiningOrder.objects.filter(status__in=['ORDERED', 'PREPARING', 'SERVED']).order_by('-created_at')
        active_reservations = Reservation.objects.filter(status=Reservation.STATUS_CHECKED_IN).select_related('guest', 'room')

        context = {
            'tables': tables,
            'menu_items': menu_items,
            'active_orders': active_orders,
            'active_reservations': active_reservations,
        }
        return render(request, 'hospitality/dining_pos.html', context)

    def post(self, request):
        # Create Dining Order & Charge to Room or Table
        table_id = request.POST.get('table_id')
        reservation_id = request.POST.get('reservation_id')
        room_number = request.POST.get('room_number', '')
        item_ids = request.POST.getlist('items')
        notes = request.POST.get('notes', '')

        table = RestaurantTable.objects.filter(id=table_id).first() if table_id else None
        res = Reservation.objects.filter(id=reservation_id).first() if reservation_id else None

        selected_items = MenuItem.objects.filter(id__in=item_ids)
        total_sum = sum(i.price for i in selected_items) or Decimal('35.00')

        order = DiningOrder.objects.create(
            table=table,
            reservation=res,
            room_number=room_number or (res.room.room_number if res else ''),
            server=request.user,
            status='BILLED' if res else 'ORDERED',
            total_amount=total_sum,
            notes=notes or f"Ordered: {', '.join([i.name for i in selected_items])}"
        )

        if table:
            table.is_occupied = True
            table.save(update_fields=['is_occupied'])

        # If billed to room, update invoice
        if res and hasattr(res, 'invoice'):
            inv = res.invoice
            inv.service_charges += total_sum
            inv.recalculate_totals()
            inv.save()

        messages.success(request, f"Dining Order #{order.id} (${total_sum}) created successfully!")
        return redirect('dining_pos')


class EventBookingListView(LoginRequiredMixin, ListView):
    """
    Conference, Wedding & Banquet Management.
    """
    model = EventBooking
    template_name = "hospitality/events_list.html"
    context_object_name = "events"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['event_spaces'] = EventSpace.objects.filter(is_active=True)
        return context


class LoyaltyDashboardView(LoginRequiredMixin, ListView):
    """
    Guest Loyalty & Rewards Engine Dashboard.
    """
    model = LoyaltyAccount
    template_name = "hospitality/loyalty_dashboard.html"
    context_object_name = "loyalty_accounts"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_members'] = LoyaltyAccount.objects.count()
        context['platinum_count'] = LoyaltyAccount.objects.filter(tier='PLATINUM').count()
        context['gold_count'] = LoyaltyAccount.objects.filter(tier='GOLD').count()
        context['recent_transactions'] = LoyaltyTransaction.objects.select_related('account__guest').order_by('-created_at')[:10]
        return context


class Guest360DetailView(LoginRequiredMixin, DetailView):
    """
    Complete Guest 360° Intelligence Profile.
    """
    model = Guest
    template_name = "hospitality/guest_360.html"
    context_object_name = "guest"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        guest = self.object
        context['loyalty'] = getattr(guest, 'loyalty_account', None)
        context['preferences'] = guest.preferences.filter(is_active=True)
        context['sentiments'] = guest.sentiment_logs.all()[:5]
        context['stays'] = guest.reservations.select_related('room__room_type', 'invoice').order_by('-check_in_date')
        
        # Calculate total lifetime spend
        total_spend = sum([s.invoice.total_amount for s in context['stays'] if hasattr(s, 'invoice')])
        context['lifetime_spend'] = total_spend
        return context
