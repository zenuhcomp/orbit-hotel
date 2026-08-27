from django.db import models
from django.utils import timezone
from datetime import time, date
from decimal import Decimal


class Floor(models.Model):
    floor_number = models.IntegerField(unique=True)
    name = models.CharField(max_length=50)
    description = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['floor_number']

    def __str__(self):
        return f"{self.name} (Floor {self.floor_number})"


class Amenity(models.Model):
    name = models.CharField(max_length=50, unique=True)
    icon = models.CharField(max_length=50, default='fa-star', help_text='Icon class name or keyword')
    price = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'), help_text='Additional nightly cost if applicable')
    description = models.TextField(blank=True, default='')

    class Meta:
        verbose_name_plural = 'Amenities'
        ordering = ['name']

    def __str__(self):
        if self.price > 0:
            return f"{self.name} (+${self.price}/night)"
        return self.name


class RoomType(models.Model):
    name = models.CharField(max_length=50, unique=True)
    code = models.CharField(max_length=10, unique=True, blank=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('100.00'))
    max_adults = models.PositiveSmallIntegerField(default=2)
    max_children = models.PositiveSmallIntegerField(default=1)
    bed_type = models.CharField(max_length=50, default='King Bed')
    description = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['base_price', 'name']

    def __str__(self):
        return f"{self.name} (${self.base_price}/night)"

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = ''.join([w[0].upper() for w in self.name.split() if w])[:4]
        super().save(*args, **kwargs)


class Room(models.Model):
    STATUS_AVAILABLE = 'AVAILABLE'
    STATUS_BOOKED = 'BOOKED'
    STATUS_OCCUPIED = 'OCCUPIED'
    STATUS_CLEANING = 'CLEANING'
    STATUS_MAINTENANCE = 'MAINTENANCE'
    STATUS_OUT_OF_ORDER = 'OUT_OF_ORDER'

    STATUS_CHOICES = [
        (STATUS_AVAILABLE, 'Available'),
        (STATUS_BOOKED, 'Booked'),
        (STATUS_OCCUPIED, 'Occupied (Checked In)'),
        (STATUS_CLEANING, 'Cleaning / Housekeeping'),
        (STATUS_MAINTENANCE, 'Under Maintenance'),
        (STATUS_OUT_OF_ORDER, 'Out of Order'),
    ]

    room_number = models.CharField(max_length=10, unique=True)
    floor = models.ForeignKey(Floor, on_delete=models.SET_NULL, null=True, blank=True, related_name='rooms')
    room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT, related_name='rooms')
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2, help_text='Nightly rate (overrides or matches room type base price)')
    capacity = models.PositiveSmallIntegerField(default=2)
    max_advance_days = models.PositiveIntegerField(default=365, help_text='Maximum allowed advance booking window in days')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE)
    amenities = models.ManyToManyField(Amenity, blank=True, related_name='rooms')
    image = models.ImageField(upload_to='rooms/', blank=True, null=True)
    description = models.TextField(blank=True, default='')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['room_number']

    def __str__(self):
        return f"Room {self.room_number} ({self.room_type.name}) - ${self.price_per_night}/night"

    def get_amenities_list(self):
        return ", ".join([a.name for a in self.amenities.all()])

    def get_total_amenities_addon(self):
        return sum([a.price for a in self.amenities.all()])

    def get_effective_nightly_rate(self):
        return self.price_per_night + self.get_total_amenities_addon()

    def is_available_for_dates(self, check_in_date, check_out_date, exclude_reservation_id=None):
        """
        Check if room has any active reservation overlapping the given dates.
        """
        from main.models import Reservation
        qs = Reservation.objects.filter(
            room=self,
            check_in_date__lt=check_out_date,
            check_out_date__gt=check_in_date,
        ).exclude(status__in=['CANCELLED', 'CHECKED_OUT'])

        if exclude_reservation_id:
            qs = qs.exclude(id=exclude_reservation_id)

        return not qs.exists()

    def is_booked_now(self):
        today = timezone.localdate() if hasattr(timezone, 'localdate') else timezone.now().date()
        from main.models import Reservation
        return Reservation.objects.filter(
            room=self,
            check_in_date__lte=today,
            check_out_date__gt=today,
        ).exclude(status__in=['CANCELLED', 'CHECKED_OUT']).exists()