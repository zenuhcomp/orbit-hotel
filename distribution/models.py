from django.db import models
from decimal import Decimal
from django.utils import timezone


class ChannelConnector(models.Model):
    CHANNEL_CHOICES = [
        ('BOOKING_COM', 'Booking.com (OTA Sync)'),
        ('EXPEDIA', 'Expedia Group (Expedia, Hotels.com)'),
        ('AIRBNB', 'Airbnb iCal / API Direct'),
        ('AGODA', 'Agoda Global Distribution'),
        ('GDS_SABRE', 'Sabre / Amadeus GDS Network'),
        ('DIRECT_WEB', 'Direct Web & Mobile Booking Engine'),
    ]

    STATUS_CHOICES = [
        ('HEALTHY', 'Active & Synchronized (2-Way)'),
        ('SYNCING', 'Sync in Progress'),
        ('ERROR', 'Authentication / Rate Sync Error'),
        ('PAUSED', 'Temporarily Paused'),
    ]

    property = models.ForeignKey('core_enterprise.Property', on_delete=models.CASCADE, related_name='channels', null=True, blank=True)
    channel_type = models.CharField(max_length=30, choices=CHANNEL_CHOICES)
    channel_name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    rate_markup_percent = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0.00'), help_text="e.g. 15.00 for +15% OTA commission markup")
    sync_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='HEALTHY')
    last_sync_at = models.DateTimeField(default=timezone.now)
    total_bookings_ingested = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['channel_name']
        verbose_name = 'Channel Connector'
        verbose_name_plural = 'Channel Connectors'

    def __str__(self):
        return f"{self.channel_name} [{self.get_sync_status_display()}]"


class ChannelSyncLog(models.Model):
    channel = models.ForeignKey(ChannelConnector, on_delete=models.CASCADE, related_name='sync_logs')
    sync_type = models.CharField(max_length=50) # RATES_PUSH, INVENTORY_PUSH, RESERVATION_PULL
    is_success = models.BooleanField(default=True)
    details = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        status = "SUCCESS" if self.is_success else "FAIL"
        return f"[{status}] {self.channel.channel_name} - {self.sync_type} ({self.created_at.strftime('%H:%M:%S')})"


class PromoCode(models.Model):
    property = models.ForeignKey('core_enterprise.Property', on_delete=models.CASCADE, related_name='promos', null=True, blank=True)
    code = models.CharField(max_length=20, unique=True)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('10.00'))
    valid_from = models.DateField(default=timezone.now)
    valid_to = models.DateField(null=True, blank=True)
    max_uses = models.PositiveIntegerField(default=100)
    times_used = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.code} (-{self.discount_percent}%)"
