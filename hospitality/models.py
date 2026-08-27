from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal
from django.utils import timezone


# =========================================================================
# 1. LOYALTY & REWARDS PROGRAM
# =========================================================================

class LoyaltyAccount(models.Model):
    TIER_CHOICES = [
        ('BRONZE', 'Bronze Explorer'),
        ('SILVER', 'Silver Elite'),
        ('GOLD', 'Gold Executive'),
        ('PLATINUM', 'Platinum Ambassador VIP'),
    ]

    guest = models.OneToOneField('guest.Guest', on_delete=models.CASCADE, related_name='loyalty_account')
    tier = models.CharField(max_length=20, choices=TIER_CHOICES, default='BRONZE')
    membership_number = models.CharField(max_length=30, unique=True)
    points_balance = models.PositiveIntegerField(default=0)
    lifetime_points = models.PositiveIntegerField(default=0)
    total_spend_usd = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    churn_risk_score = models.FloatField(default=0.1, help_text="AI Predicted Churn Risk (0.0 to 1.0)")
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-points_balance']
        verbose_name = 'Loyalty Account'
        verbose_name_plural = 'Loyalty Accounts'

    def __str__(self):
        return f"{self.guest.get_full_name()} - {self.get_tier_display()} ({self.points_balance} pts)"

    def recalculate_tier(self):
        if self.lifetime_points >= 25000:
            self.tier = 'PLATINUM'
        elif self.lifetime_points >= 10000:
            self.tier = 'GOLD'
        elif self.lifetime_points >= 3000:
            self.tier = 'SILVER'
        else:
            self.tier = 'BRONZE'


class LoyaltyTransaction(models.Model):
    TYPE_CHOICES = [
        ('EARNED', 'Points Earned from Stay/Dining'),
        ('REDEEMED', 'Points Redeemed for Reward'),
        ('ADJUSTMENT', 'Staff / AI Goodwill Adjustment'),
    ]

    account = models.ForeignKey(LoyaltyAccount, on_delete=models.CASCADE, related_name='transactions')
    points = models.IntegerField(help_text="Positive for earned, negative for redeemed")
    transaction_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='EARNED')
    notes = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.account.membership_number}: {self.points:+d} pts ({self.transaction_type})"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            self.account.points_balance = max(0, self.account.points_balance + self.points)
            if self.points > 0:
                self.account.lifetime_points += self.points
            self.account.recalculate_tier()
            self.account.save()


# =========================================================================
# 2. FOOD & BEVERAGE (F&B) MANAGEMENT
# =========================================================================

class RestaurantTable(models.Model):
    property = models.ForeignKey('core_enterprise.Property', on_delete=models.CASCADE, related_name='dining_tables', null=True, blank=True)
    table_number = models.CharField(max_length=10)
    capacity = models.PositiveSmallIntegerField(default=4)
    location_area = models.CharField(max_length=50, default='Main Dining Room') # Terrace, Poolside, Lounge
    is_occupied = models.BooleanField(default=False)

    class Meta:
        ordering = ['location_area', 'table_number']
        verbose_name = 'Restaurant Table'
        verbose_name_plural = 'Restaurant Tables'

    def __str__(self):
        return f"Table {self.table_number} ({self.location_area}) - Seats {self.capacity}"


class MenuItem(models.Model):
    CATEGORY_CHOICES = [
        ('APPETIZER', 'Starters & Appetizers'),
        ('MAIN', 'Main Entrees'),
        ('DESSERT', 'Desserts & Sweets'),
        ('BEVERAGE', 'Beverages & Cocktails'),
        ('BREAKFAST', 'Breakfast Specials'),
    ]

    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='MAIN')
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    cost_of_goods = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'), help_text="Recipe ingredient cost")
    description = models.TextField(blank=True, default='')
    is_available = models.BooleanField(default=True)
    allergens = models.CharField(max_length=100, blank=True, default='', help_text="e.g. Dairy, Nuts, Gluten")

    class Meta:
        ordering = ['category', 'name']
        verbose_name = 'Menu Item'
        verbose_name_plural = 'Menu Items'

    def __str__(self):
        return f"{self.name} (${self.price})"


class DiningOrder(models.Model):
    STATUS_CHOICES = [
        ('ORDERED', 'Order Placed'),
        ('PREPARING', 'In Kitchen / Bar'),
        ('SERVED', 'Served / Delivered'),
        ('BILLED', 'Billed to Room / Folio'),
        ('CANCELLED', 'Cancelled'),
    ]

    table = models.ForeignKey(RestaurantTable, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    reservation = models.ForeignKey('main.Reservation', on_delete=models.SET_NULL, null=True, blank=True, related_name='dining_orders')
    room_number = models.CharField(max_length=10, blank=True, default='')
    server = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ORDERED')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Dining Order'
        verbose_name_plural = 'Dining Orders'

    def __str__(self):
        target = f"Room {self.room_number}" if self.room_number else (f"Table {self.table.table_number}" if self.table else "Takeaway")
        return f"Order #{self.id} for {target} (${self.total_amount})"


# =========================================================================
# 3. EVENTS & CONFERENCE BANQUET MANAGEMENT
# =========================================================================

class EventSpace(models.Model):
    property = models.ForeignKey('core_enterprise.Property', on_delete=models.CASCADE, related_name='event_spaces', null=True, blank=True)
    name = models.CharField(max_length=100) # Grand Ballroom, Oceanview Boardroom
    capacity_seated = models.PositiveIntegerField(default=100)
    capacity_cocktail = models.PositiveIntegerField(default=150)
    hourly_rate = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('150.00'))
    day_rate = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('1200.00'))
    description = models.TextField(blank=True, default='')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Event Space'
        verbose_name_plural = 'Event Spaces'

    def __str__(self):
        return f"{self.name} (Capacity: {self.capacity_seated} seated)"


class EventBooking(models.Model):
    TYPE_CHOICES = [
        ('CONFERENCE', 'Corporate Conference / Summit'),
        ('WEDDING', 'Wedding Reception & Banquet'),
        ('MEETING', 'Executive Board Meeting'),
        ('GALA', 'Charity Gala / Private Dinner'),
    ]

    property = models.ForeignKey('core_enterprise.Property', on_delete=models.CASCADE, related_name='event_bookings', null=True, blank=True)
    event_space = models.ForeignKey(EventSpace, on_delete=models.CASCADE, related_name='bookings')
    organizer = models.ForeignKey('guest.Guest', on_delete=models.PROTECT, related_name='organized_events')
    event_name = models.CharField(max_length=150)
    event_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='CONFERENCE')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    attendees_count = models.PositiveIntegerField(default=50)
    total_quote = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    is_confirmed = models.BooleanField(default=False)
    beo_notes = models.TextField(blank=True, default='', help_text="Banquet Event Order: AV setup, catering menu, seating arrangement")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-start_time']
        verbose_name = 'Event Booking'
        verbose_name_plural = 'Event Bookings'

    def __str__(self):
        return f"{self.event_name} ({self.event_space.name}) [{self.start_time.strftime('%Y-%m-%d')}]"


# =========================================================================
# 4. GUEST 360 & SENTIMENT INTELLIGENCE
# =========================================================================

class GuestPreference(models.Model):
    PREF_CHOICES = [
        ('ROOM', 'Room & Bedding Preference'),
        ('DIETARY', 'Dietary & Beverage Restriction'),
        ('WELLNESS', 'Spa & Wellness Request'),
        ('BILLING', 'Billing & Corporate Invoice Rule'),
    ]

    guest = models.ForeignKey('guest.Guest', on_delete=models.CASCADE, related_name='preferences')
    pref_type = models.CharField(max_length=20, choices=PREF_CHOICES, default='ROOM')
    preference_key = models.CharField(max_length=100) # e.g. "Feather-free pillows", "High Floor"
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.guest.get_full_name()}: {self.preference_key}"


class GuestSentimentRecord(models.Model):
    guest = models.ForeignKey('guest.Guest', on_delete=models.CASCADE, related_name='sentiment_logs')
    sentiment_score = models.FloatField(default=0.8, help_text="Score from -1.0 to +1.0")
    source_channel = models.CharField(max_length=50, default='In-Stay Chat') # Survey, Review, Front Desk
    summary_text = models.TextField()
    ai_recovery_action = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.guest.get_full_name()} Sentiment: {self.sentiment_score:.2f} ({self.source_channel})"
