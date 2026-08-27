from django.db import models
from decimal import Decimal
from django.utils import timezone


class HotelGroup(models.Model):
    name = models.CharField(max_length=150)
    corporate_code = models.CharField(max_length=20, unique=True)
    hq_country = models.CharField(max_length=50, default='United States')
    base_currency = models.CharField(max_length=3, default='USD')
    description = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Hotel Group'
        verbose_name_plural = 'Hotel Groups'

    def __str__(self):
        return f"{self.name} ({self.corporate_code})"


class Property(models.Model):
    PROPERTY_TYPE_CHOICES = [
        ('HOTEL', 'Boutique & Luxury Hotel'),
        ('RESORT', 'All-Inclusive Resort & Spa'),
        ('SERVICED_APT', 'Serviced Apartments'),
        ('LODGE', 'Eco-Lodge & Safari Camp'),
        ('HOSTEL', 'Modern Boutique Hostel'),
        ('VILLAS', 'Private Luxury Villas'),
        ('MIXED_USE', 'Mixed-Use Hospitality Complex'),
    ]

    group = models.ForeignKey(HotelGroup, on_delete=models.CASCADE, related_name='properties')
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=10, unique=True)
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPE_CHOICES, default='HOTEL')
    time_zone = models.CharField(max_length=50, default='UTC')
    currency = models.CharField(max_length=3, default='USD')
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    phone = models.CharField(max_length=30, blank=True, default='')
    email = models.EmailField(blank=True, default='')
    check_in_time = models.TimeField(default="15:00:00")
    check_out_time = models.TimeField(default="11:00:00")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Properties'

    def __str__(self):
        return f"{self.name} [{self.code}] ({self.get_property_type_display()})"


class ClusterOrWing(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='wings')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, blank=True, default='')
    description = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['property', 'name']
        verbose_name = 'Wing / Cluster'
        verbose_name_plural = 'Wings & Clusters'

    def __str__(self):
        return f"{self.name} ({self.property.name})"


class DynamicRatePlan(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='rate_plans')
    room_type = models.ForeignKey('room.RoomType', on_delete=models.CASCADE, related_name='dynamic_rates')
    name = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField()
    multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=Decimal('1.00'), help_text="e.g. 1.15 for +15% demand surge")
    override_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    min_stay_nights = models.PositiveSmallIntegerField(default=1)
    max_stay_nights = models.PositiveSmallIntegerField(default=30)
    is_closed_to_arrival = models.BooleanField(default=False)
    ai_generated = models.BooleanField(default=False)
    ai_confidence_score = models.FloatField(default=0.0)
    reason = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['start_date', 'room_type']
        verbose_name = 'Dynamic Rate Plan'
        verbose_name_plural = 'Dynamic Rate Plans'

    def __str__(self):
        return f"{self.name} ({self.room_type.name}) [{self.start_date} to {self.end_date}] x{self.multiplier}"

    def get_effective_price(self, base_price):
        if self.override_price is not None:
            return self.override_price
        return (base_price * self.multiplier).quantize(Decimal('0.01'))


class PropertyFacility(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='facilities')
    name = models.CharField(max_length=100)
    facility_type = models.CharField(max_length=50, default='General') # Pool, Spa, Gym, Business Center
    description = models.TextField(blank=True, default='')
    is_operational = models.BooleanField(default=True)

    class Meta:
        ordering = ['property', 'name']
        verbose_name_plural = 'Property Facilities'

    def __str__(self):
        return f"{self.name} - {self.property.name}"
