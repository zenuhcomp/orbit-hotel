from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
import math


class Reservation(models.Model):
    STATUS_PENDING = 'PENDING'
    STATUS_CONFIRMED = 'CONFIRMED'
    STATUS_CHECKED_IN = 'CHECKED_IN'
    STATUS_CHECKED_OUT = 'CHECKED_OUT'
    STATUS_CANCELLED = 'CANCELLED'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending Confirmation'),
        (STATUS_CONFIRMED, 'Confirmed'),
        (STATUS_CHECKED_IN, 'Checked In (Active Stay)'),
        (STATUS_CHECKED_OUT, 'Checked Out (Completed)'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    room = models.ForeignKey('room.Room', on_delete=models.PROTECT, related_name='reservations')
    guest = models.ForeignKey('guest.Guest', on_delete=models.PROTECT, related_name='reservations')
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    num_adults = models.PositiveSmallIntegerField(default=1)
    num_children = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_CONFIRMED)
    special_requests = models.TextField(blank=True, default='')
    estimated_total = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-check_in_date', '-id']

    def __str__(self):
        return f"Booking #{self.id}: Room {self.room.room_number} for {self.guest.get_full_name()} ({self.check_in_date} to {self.check_out_date})"

    def get_absolute_url(self):
        return reverse('reservation_detail', args=[str(self.id)])

    def get_nights(self):
        delta = (self.check_out_date - self.check_in_date).days
        return max(1, delta)

    def calculate_estimated_cost(self):
        nights = self.get_nights()
        rate = self.room.get_effective_nightly_rate()
        return rate * nights

    def save(self, *args, **kwargs):
        if not self.estimated_total or self.estimated_total == Decimal('0.00'):
            self.estimated_total = self.calculate_estimated_cost()
        super().save(*args, **kwargs)

    @property
    def is_active_stay(self):
        return self.status == self.STATUS_CHECKED_IN

    def can_check_in(self):
        return self.status == self.STATUS_CONFIRMED and not hasattr(self, 'check_in_record')

    def can_check_out(self):
        return self.status == self.STATUS_CHECKED_IN and hasattr(self, 'check_in_record') and not hasattr(self.check_in_record, 'check_out_record')


class CheckIn(models.Model):
    reservation = models.OneToOneField(Reservation, on_delete=models.CASCADE, related_name='check_in_record')
    check_in_time = models.DateTimeField(default=timezone.now)
    keycard_number = models.CharField(max_length=50, blank=True, default='')
    initial_deposit = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    receptionist = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='processed_checkins')
    notes = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['-check_in_time']

    def __str__(self):
        return f"Check-In #{self.id}: Reservation #{self.reservation.id} (Room {self.reservation.room.room_number})"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            # Update reservation status to CHECKED_IN
            self.reservation.status = Reservation.STATUS_CHECKED_IN
            self.reservation.save(update_fields=['status'])
            
            # Update room status to OCCUPIED
            room = self.reservation.room
            room.status = room.STATUS_OCCUPIED
            room.save(update_fields=['status'])

            # Automatically ensure an invoice exists for this stay
            from operations.models import Invoice
            invoice, created = Invoice.objects.get_or_create(
                reservation=self.reservation,
                defaults={
                    'guest': self.reservation.guest,
                    'due_date': self.reservation.check_out_date,
                }
            )
            invoice.recalculate_totals()
            invoice.save()


class CheckOut(models.Model):
    check_in = models.OneToOneField(CheckIn, on_delete=models.CASCADE, related_name='check_out_record')
    check_out_time = models.DateTimeField(default=timezone.now)
    actual_stay_days = models.PositiveIntegerField(default=1)
    damage_incidentals = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), help_text='Additional charges for damages or incidentals')
    receptionist = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='processed_checkouts')
    notes = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['-check_out_time']

    def __str__(self):
        return f"Check-Out #{self.id} for Check-In #{self.check_in.id}"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        if is_new and not self.actual_stay_days:
            diff = self.check_out_time - self.check_in.check_in_time
            self.actual_stay_days = max(1, math.ceil(diff.total_seconds() / 86400))
        
        super().save(*args, **kwargs)
        
        if is_new:
            reservation = self.check_in.reservation
            reservation.status = Reservation.STATUS_CHECKED_OUT
            reservation.save(update_fields=['status'])

            # Set room to CLEANING status automatically
            room = reservation.room
            room.status = room.STATUS_CLEANING
            room.save(update_fields=['status'])

            # Automatically create a housekeeping turnaround task
            from operations.models import HousekeepingTask
            HousekeepingTask.objects.create(
                room=room,
                task_type=HousekeepingTask.TASK_CHECKOUT,
                priority=HousekeepingTask.PRIORITY_HIGH,
                status=HousekeepingTask.STATUS_PENDING,
                notes=f"Post checkout cleaning for guest {reservation.guest.get_full_name()}.",
            )

            # Update invoice
            if hasattr(reservation, 'invoice'):
                inv = reservation.invoice
                inv.recalculate_totals()
                inv.save()
