from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
import uuid


class StaffProfile(models.Model):
    ROLE_MANAGER = 'MANAGER'
    ROLE_RECEPTIONIST = 'RECEPTIONIST'
    ROLE_HOUSEKEEPING = 'HOUSEKEEPING'
    ROLE_MAINTENANCE = 'MAINTENANCE'
    ROLE_CASHIER = 'CASHIER'
    ROLE_ADMIN = 'ADMIN'

    ROLE_CHOICES = [
        (ROLE_ADMIN, 'System Administrator'),
        (ROLE_MANAGER, 'Hotel General Manager'),
        (ROLE_RECEPTIONIST, 'Front Desk / Receptionist'),
        (ROLE_HOUSEKEEPING, 'Housekeeping Staff'),
        (ROLE_MAINTENANCE, 'Maintenance Technician'),
        (ROLE_CASHIER, 'Billing Cashier / Accountant'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='staff_profile')
    staff_id = models.CharField(max_length=20, unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_RECEPTIONIST)
    phone_number = models.CharField(max_length=20, blank=True, default='')
    department = models.CharField(max_length=50, default='Front Desk')
    hire_date = models.DateField(default=timezone.now)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['staff_id']

    def __str__(self):
        return f"{self.staff_id} - {self.user.get_full_name() or self.user.username} ({self.get_role_display()})"


class HousekeepingTask(models.Model):
    TASK_DAILY = 'DAILY_CLEANING'
    TASK_DEEP = 'DEEP_CLEANING'
    TASK_CHECKOUT = 'CHECKOUT_CLEANING'
    TASK_SANITIZATION = 'SANITIZATION'
    TASK_INSPECTION = 'INSPECTION'

    TASK_CHOICES = [
        (TASK_DAILY, 'Daily Routine Cleaning'),
        (TASK_DEEP, 'Deep Spring Cleaning'),
        (TASK_CHECKOUT, 'Post-Checkout Room Turnaround'),
        (TASK_SANITIZATION, 'Sanitization & Disinfection'),
        (TASK_INSPECTION, 'Room Quality Inspection'),
    ]

    PRIORITY_LOW = 'LOW'
    PRIORITY_MEDIUM = 'MEDIUM'
    PRIORITY_HIGH = 'HIGH'
    PRIORITY_URGENT = 'URGENT'

    PRIORITY_CHOICES = [
        (PRIORITY_LOW, 'Low Priority'),
        (PRIORITY_MEDIUM, 'Medium Priority'),
        (PRIORITY_HIGH, 'High Priority'),
        (PRIORITY_URGENT, 'Urgent / Immediate'),
    ]

    STATUS_PENDING = 'PENDING'
    STATUS_IN_PROGRESS = 'IN_PROGRESS'
    STATUS_INSPECTED = 'INSPECTED'
    STATUS_COMPLETED = 'COMPLETED'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_IN_PROGRESS, 'In Progress'),
        (STATUS_INSPECTED, 'Inspected'),
        (STATUS_COMPLETED, 'Completed'),
    ]

    room = models.ForeignKey('room.Room', on_delete=models.CASCADE, related_name='housekeeping_tasks')
    task_type = models.CharField(max_length=30, choices=TASK_CHOICES, default=TASK_DAILY)
    priority = models.CharField(max_length=15, choices=PRIORITY_CHOICES, default=PRIORITY_MEDIUM)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    assigned_staff = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='cleaning_tasks')
    scheduled_date = models.DateField(default=timezone.now)
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-priority', '-created_at']

    def __str__(self):
        return f"Cleaning Room {self.room.room_number} [{self.get_task_type_display()}] - {self.get_status_display()}"


class MaintenanceTicket(models.Model):
    CATEGORY_PLUMBING = 'PLUMBING'
    CATEGORY_ELECTRICAL = 'ELECTRICAL'
    CATEGORY_HVAC = 'HVAC'
    CATEGORY_FURNITURE = 'FURNITURE'
    CATEGORY_APPLIANCE = 'APPLIANCE'
    CATEGORY_STRUCTURAL = 'STRUCTURAL'
    CATEGORY_OTHER = 'OTHER'

    CATEGORY_CHOICES = [
        (CATEGORY_PLUMBING, 'Plumbing & Water'),
        (CATEGORY_ELECTRICAL, 'Electrical & Lighting'),
        (CATEGORY_HVAC, 'Air Conditioning & Heating (HVAC)'),
        (CATEGORY_FURNITURE, 'Furniture & Bedding'),
        (CATEGORY_APPLIANCE, 'Appliances & TV/Electronics'),
        (CATEGORY_STRUCTURAL, 'Doors, Windows & Locks'),
        (CATEGORY_OTHER, 'General Repairs'),
    ]

    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical / Out of Order'),
    ]

    STATUS_REPORTED = 'REPORTED'
    STATUS_IN_PROGRESS = 'IN_PROGRESS'
    STATUS_RESOLVED = 'RESOLVED'
    STATUS_CLOSED = 'CLOSED'

    STATUS_CHOICES = [
        (STATUS_REPORTED, 'Reported'),
        (STATUS_IN_PROGRESS, 'In Progress'),
        (STATUS_RESOLVED, 'Resolved'),
        (STATUS_CLOSED, 'Closed / Verified'),
    ]

    room = models.ForeignKey('room.Room', on_delete=models.CASCADE, related_name='maintenance_tickets')
    title = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default=CATEGORY_OTHER)
    priority = models.CharField(max_length=15, choices=PRIORITY_CHOICES, default='MEDIUM')
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_REPORTED)
    reported_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reported_tickets')
    assigned_to = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='maintenance_tickets')
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    actual_cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    resolution_notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-priority', '-created_at']

    def __str__(self):
        return f"Ticket #{self.id}: {self.title} (Room {self.room.room_number}) - {self.get_status_display()}"


class ServiceCategory(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, default='')

    class Meta:
        verbose_name_plural = 'Service Categories'

    def __str__(self):
        return self.name


class Service(models.Model):
    UNIT_FIXED = 'PER_USE'
    UNIT_NIGHT = 'PER_NIGHT'
    UNIT_PERSON = 'PER_PERSON'
    UNIT_HOUR = 'PER_HOUR'

    UNIT_CHOICES = [
        (UNIT_FIXED, 'Per Order / Use'),
        (UNIT_NIGHT, 'Per Night'),
        (UNIT_PERSON, 'Per Person'),
        (UNIT_HOUR, 'Per Hour'),
    ]

    category = models.ForeignKey(ServiceCategory, on_delete=models.CASCADE, related_name='services')
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    unit_type = models.CharField(max_length=20, choices=UNIT_CHOICES, default=UNIT_FIXED)
    description = models.TextField(blank=True, default='')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['category', 'name']

    def __str__(self):
        return f"{self.name} (${self.price} {self.get_unit_type_display()})"


class ServiceOrder(models.Model):
    STATUS_PENDING = 'PENDING'
    STATUS_DELIVERED = 'DELIVERED'
    STATUS_BILLED = 'BILLED'
    STATUS_CANCELLED = 'CANCELLED'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Ordered / Pending'),
        (STATUS_DELIVERED, 'Fulfilled / Delivered'),
        (STATUS_BILLED, 'Billed to Room / Invoice'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    reservation = models.ForeignKey('main.Reservation', on_delete=models.CASCADE, related_name='service_orders')
    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    ordered_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['-ordered_at']

    def save(self, *args, **kwargs):
        if not self.unit_price:
            self.unit_price = self.service.price
        self.total_price = self.unit_price * self.quantity
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order #{self.id}: {self.quantity}x {self.service.name} for Reservation #{self.reservation_id}"


class Invoice(models.Model):
    STATUS_UNPAID = 'UNPAID'
    STATUS_PARTIAL = 'PARTIAL'
    STATUS_PAID = 'PAID'
    STATUS_REFUNDED = 'REFUNDED'

    STATUS_CHOICES = [
        (STATUS_UNPAID, 'Unpaid'),
        (STATUS_PARTIAL, 'Partially Paid'),
        (STATUS_PAID, 'Paid in Full'),
        (STATUS_REFUNDED, 'Refunded'),
    ]

    invoice_number = models.CharField(max_length=30, unique=True, blank=True)
    reservation = models.OneToOneField('main.Reservation', on_delete=models.CASCADE, related_name='invoice')
    guest = models.ForeignKey('guest.Guest', on_delete=models.CASCADE, related_name='invoices')
    issue_date = models.DateField(default=timezone.now)
    due_date = models.DateField(default=timezone.now)
    
    room_charges = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    amenities_charges = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    service_charges = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('10.00'), help_text='Tax % percentage (e.g. 10 for 10% VAT)')
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    balance_due = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=STATUS_UNPAID)
    notes = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['-issue_date', '-id']

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.guest.get_full_name()} (${self.total_amount})"

    def generate_invoice_number(self):
        year = timezone.now().strftime('%Y')
        return f"INV-{year}-{uuid.uuid4().hex[:6].upper()}"

    def recalculate_totals(self):
        # Calculate stay duration
        nights = max(1, (self.reservation.check_out_date - self.reservation.check_in_date).days)
        self.room_charges = self.reservation.room.price_per_night * nights
        self.amenities_charges = self.reservation.room.get_total_amenities_addon() * nights
        
        # Calculate delivered / billed service orders
        services_sum = sum([order.total_price for order in self.reservation.service_orders.exclude(status='CANCELLED')])
        self.service_charges = Decimal(str(services_sum)) if services_sum else Decimal('0.00')

        subtotal = self.room_charges + self.amenities_charges + self.service_charges - self.discount_amount
        if subtotal < 0:
            subtotal = Decimal('0.00')

        self.tax_amount = (subtotal * (self.tax_rate / Decimal('100.00'))).quantize(Decimal('0.01'))
        self.total_amount = subtotal + self.tax_amount

        # Update paid sum
        payments_sum = sum([p.amount for p in self.payments.all()])
        self.paid_amount = Decimal(str(payments_sum)) if payments_sum else Decimal('0.00')
        self.balance_due = max(Decimal('0.00'), self.total_amount - self.paid_amount)

        if self.paid_amount >= self.total_amount and self.total_amount > 0:
            self.status = self.STATUS_PAID
        elif self.paid_amount > 0:
            self.status = self.STATUS_PARTIAL
        else:
            self.status = self.STATUS_UNPAID

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = self.generate_invoice_number()
        super().save(*args, **kwargs)


class Payment(models.Model):
    METHOD_CASH = 'CASH'
    METHOD_CREDIT_CARD = 'CREDIT_CARD'
    METHOD_DEBIT_CARD = 'DEBIT_CARD'
    METHOD_BANK_TRANSFER = 'BANK_TRANSFER'
    METHOD_MOBILE_MONEY = 'MOBILE_MONEY'
    METHOD_ONLINE = 'ONLINE'

    METHOD_CHOICES = [
        (METHOD_CASH, 'Cash'),
        (METHOD_CREDIT_CARD, 'Credit Card (Visa / Mastercard / Amex)'),
        (METHOD_DEBIT_CARD, 'Debit Card'),
        (METHOD_BANK_TRANSFER, 'Bank Wire Transfer'),
        (METHOD_MOBILE_MONEY, 'Mobile Payment'),
        (METHOD_ONLINE, 'Online Payment Gateway'),
    ]

    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='payments')
    payment_date = models.DateTimeField(default=timezone.now)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=25, choices=METHOD_CHOICES, default=METHOD_CASH)
    transaction_id = models.CharField(max_length=100, blank=True, default='')
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['-payment_date']

    def __str__(self):
        return f"Payment of ${self.amount} for {self.invoice.invoice_number} ({self.get_payment_method_display()})"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.invoice.recalculate_totals()
        self.invoice.save()


class ContactMessage(models.Model):
    STATUS_NEW = 'NEW'
    STATUS_IN_PROGRESS = 'IN_PROGRESS'
    STATUS_RESOLVED = 'RESOLVED'

    STATUS_CHOICES = [
        (STATUS_NEW, 'New Inquiry'),
        (STATUS_IN_PROGRESS, 'In Progress'),
        (STATUS_RESOLVED, 'Resolved / Replied'),
    ]

    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=25, blank=True, default='')
    subject = models.CharField(max_length=150)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
    admin_notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Message from {self.name} - {self.subject} [{self.get_status_display()}]"


# =========================================================================
# CENTRAL UNIFIED TASK ENGINE & ENTERPRISE INVENTORY
# =========================================================================

class CentralTask(models.Model):
    DEPT_CHOICES = [
        ('FRONT_DESK', 'Front Desk & Concierge'),
        ('HOUSEKEEPING', 'Housekeeping & Laundry'),
        ('MAINTENANCE', 'Engineering & Maintenance'),
        ('FOOD_BEVERAGE', 'Food & Beverage / Banqueting'),
        ('FINANCE', 'Finance & Cashier'),
        ('SECURITY', 'Security & Safety'),
        ('MANAGEMENT', 'General Hotel Management'),
    ]

    PRIORITY_CHOICES = [
        ('LOW', 'Low Priority'),
        ('MEDIUM', 'Medium Priority'),
        ('HIGH', 'High Priority'),
        ('URGENT', 'Urgent / Immediate Action Required'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending Assignment'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    title = models.CharField(max_length=150)
    department = models.CharField(max_length=30, choices=DEPT_CHOICES, default='FRONT_DESK')
    priority = models.CharField(max_length=15, choices=PRIORITY_CHOICES, default='MEDIUM')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    assigned_to = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='central_tasks')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='delegated_tasks')
    sla_deadline = models.DateTimeField(null=True, blank=True)
    description = models.TextField(blank=True, default='')
    checklist = models.JSONField(default=list, blank=True)
    ai_generated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-priority', '-created_at']
        verbose_name = 'Central Task'
        verbose_name_plural = 'Central Tasks'

    def __str__(self):
        return f"[{self.get_department_display()}] {self.title} - {self.get_status_display()}"


class Supplier(models.Model):
    name = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=100, blank=True, default='')
    email = models.EmailField(blank=True, default='')
    phone = models.CharField(max_length=30, blank=True, default='')
    category = models.CharField(max_length=50, default='Linens & Toiletries')
    rating = models.FloatField(default=4.8)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.category})"


class InventoryItem(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, default='Linens')
    sku = models.CharField(max_length=30, unique=True)
    current_stock = models.PositiveIntegerField(default=100)
    minimum_par_level = models.PositiveIntegerField(default=20, help_text="AI auto-reorders when stock dips below this")
    unit_cost = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('5.00'))
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name='inventory_items')

    class Meta:
        ordering = ['category', 'name']
        verbose_name = 'Inventory Item'
        verbose_name_plural = 'Inventory Items'

    def __str__(self):
        return f"{self.name} (Stock: {self.current_stock}, Par: {self.minimum_par_level})"

    @property
    def is_low_stock(self):
        return self.current_stock <= self.minimum_par_level


class PurchaseOrder(models.Model):
    STATUS_CHOICES = [
        ('DRAFT', 'Draft / AI Suggested'),
        ('SUBMITTED', 'Submitted for Manager Approval'),
        ('APPROVED', 'Approved by Management'),
        ('DELIVERED', 'Delivered & Stock Updated'),
        ('CANCELLED', 'Cancelled'),
    ]

    po_number = models.CharField(max_length=30, unique=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='purchase_orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"PO #{self.po_number} - {self.supplier.name} (${self.total_amount})"


class NightAuditLog(models.Model):
    audit_date = models.DateField(default=timezone.now, unique=True)
    total_revenue_closed = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    occupancy_rate_closed = models.FloatField(default=0.0)
    discrepancies_count = models.PositiveIntegerField(default=0)
    ai_audit_summary = models.TextField(blank=True, default='')
    auditor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-audit_date']
        verbose_name = 'Night Audit Log'
        verbose_name_plural = 'Night Audit Logs'

    def __str__(self):
        return f"Night Audit {self.audit_date}: ${self.total_revenue_closed} ({self.occupancy_rate_closed}%)"

