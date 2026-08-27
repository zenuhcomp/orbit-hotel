from django.db import models


class Guest(models.Model):
    ID_TYPE_PASSPORT = 'PASSPORT'
    ID_TYPE_NATIONAL_ID = 'NATIONAL_ID'
    ID_TYPE_DRIVERS_LICENSE = 'DRIVERS_LICENSE'
    ID_TYPE_OTHER = 'OTHER'

    ID_TYPE_CHOICES = [
        (ID_TYPE_PASSPORT, 'Passport'),
        (ID_TYPE_NATIONAL_ID, 'National Identity Card'),
        (ID_TYPE_DRIVERS_LICENSE, "Driver's License"),
        (ID_TYPE_OTHER, 'Other Government ID'),
    ]

    TITLE_CHOICES = [
        ('Mr.', 'Mr.'),
        ('Mrs.', 'Mrs.'),
        ('Ms.', 'Ms.'),
        ('Dr.', 'Dr.'),
        ('Prof.', 'Prof.'),
    ]

    title = models.CharField(max_length=10, choices=TITLE_CHOICES, default='Mr.')
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20)
    id_type = models.CharField(max_length=20, choices=ID_TYPE_CHOICES, default=ID_TYPE_NATIONAL_ID)
    government_id = models.CharField(max_length=50)
    nationality = models.CharField(max_length=50, blank=True, default='')
    address = models.TextField(max_length=255, blank=True, default='')
    city = models.CharField(max_length=50, blank=True, default='')
    country = models.CharField(max_length=50, blank=True, default='')
    date_of_birth = models.DateField(null=True, blank=True)
    vip_status = models.BooleanField(default=False, help_text='Mark as VIP guest for premium service')
    notes = models.TextField(blank=True, default='', help_text='Guest preferences, dietary restrictions, special requirements')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return f"{self.title} {self.first_name} {self.last_name} ({self.email})"

    def get_full_name(self):
        return f"{self.title} {self.first_name} {self.last_name}".strip()

    def get_total_bookings_count(self):
        return self.reservations.count()