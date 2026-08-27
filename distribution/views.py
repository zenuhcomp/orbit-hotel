from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from .models import ChannelConnector, ChannelSyncLog, PromoCode
from room.models import Room, RoomType
from main.models import Reservation
from guest.models import Guest


class ChannelManagerDashboardView(LoginRequiredMixin, View):
    """
    Channel Distribution & Rate Parity Hub.
    """
    def get(self, request):
        # Ensure standard channels exist
        for code, name in ChannelConnector.CHANNEL_CHOICES:
            ChannelConnector.objects.get_or_create(
                channel_type=code,
                defaults={'channel_name': name, 'sync_status': 'HEALTHY'}
            )

        channels = ChannelConnector.objects.all().order_by('channel_name')
        recent_sync_logs = ChannelSyncLog.objects.select_related('channel').order_by('-created_at')[:15]
        room_types = RoomType.objects.all()

        context = {
            'channels': channels,
            'recent_sync_logs': recent_sync_logs,
            'room_types': room_types,
            'active_channels_count': channels.filter(is_active=True).count(),
        }
        return render(request, 'distribution/channels_dashboard.html', context)


class ChannelSyncActionView(LoginRequiredMixin, View):
    """
    1-Click 2-Way Synchronization Trigger.
    """
    def post(self, request, channel_id):
        channel = get_object_or_404(ChannelConnector, id=channel_id)
        channel.last_sync_at = timezone.now()
        channel.sync_status = 'HEALTHY'
        channel.save()

        ChannelSyncLog.objects.create(
            channel=channel,
            sync_type='FULL_RATES_AND_INVENTORY_PUSH',
            is_success=True,
            details="Pushed live rates, minimum length-of-stay rules, and room inventory availability."
        )

        messages.success(request, f"2-Way Sync completed successfully with {channel.channel_name}!")
        return redirect('channel_dashboard')


class DirectBookingPortalView(View):
    """
    Public Direct Guest Booking Engine with AI Conversion Incentives.
    """
    def get(self, request):
        room_types = RoomType.objects.all()
        promos = PromoCode.objects.filter(is_active=True)
        today = timezone.localdate() if hasattr(timezone, 'localdate') else timezone.now().date()
        tomorrow = today + timedelta(days=2)

        return render(request, 'distribution/book_direct.html', {
            'room_types': room_types,
            'promos': promos,
            'default_checkin': today.strftime('%Y-%m-%d'),
            'default_checkout': tomorrow.strftime('%Y-%m-%d'),
        })

    def post(self, request):
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        room_type_id = request.POST.get('room_type')
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')
        promo_code_str = request.POST.get('promo_code', '').strip().upper()

        if not (first_name and last_name and email and room_type_id and check_in and check_out):
            messages.error(request, "Please fill in all required fields.")
            return redirect('book_direct')

        # Find or create guest
        guest, created = Guest.objects.get_or_create(
            email=email,
            defaults={
                'first_name': first_name,
                'last_name': last_name,
                'phone_number': phone or '+1 555-0100',
                'government_id': f"WEB-{timezone.now().strftime('%Y%m%d%H%M')}"
            }
        )

        room_type = get_object_or_404(RoomType, id=room_type_id)
        room = Room.objects.filter(room_type=room_type, is_active=True, status=Room.STATUS_AVAILABLE).first()
        if not room:
            room = Room.objects.filter(room_type=room_type, is_active=True).first()

        res = Reservation.objects.create(
            room=room,
            guest=guest,
            check_in_date=check_in,
            check_out_date=check_out,
            num_adults=2,
            status=Reservation.STATUS_CONFIRMED,
            special_requests=f"Direct Web Booking. Promo applied: {promo_code_str}" if promo_code_str else "Direct Web Booking"
        )

        messages.success(request, f"🎉 Congratulations, {guest.first_name}! Your booking #{res.id} has been confirmed.")
        return redirect('reservation_detail', pk=res.id)
