from django.db import models
from django.utils import timezone
from decimal import Decimal


class SmartAsset(models.Model):
    ASSET_TYPES = [
        ('HVAC', 'HVAC / Climate Control Unit'),
        ('LOCK', 'Smart RFID/BLE Keyless Door Lock'),
        ('THERMOSTAT', 'Smart Room Thermostat'),
        ('POWER_METER', 'Smart Energy & Power Meter'),
        ('WATER_METER', 'Smart Water Flow Sensor'),
        ('ELEVATOR', 'Elevator Motor & Traction System'),
        ('GENERATOR', 'Backup Diesel Generator'),
        ('MINIBAR', 'Smart RFID Inventory Minibar'),
    ]

    property = models.ForeignKey('core_enterprise.Property', on_delete=models.CASCADE, related_name='smart_assets', null=True, blank=True)
    room = models.ForeignKey('room.Room', on_delete=models.SET_NULL, null=True, blank=True, related_name='smart_assets')
    asset_name = models.CharField(max_length=100)
    asset_type = models.CharField(max_length=30, choices=ASSET_TYPES)
    device_uid = models.CharField(max_length=100, unique=True)
    installed_on = models.DateField(default=timezone.now)
    last_service_date = models.DateField(null=True, blank=True)
    expected_lifespan_months = models.PositiveIntegerField(default=60)
    current_health_score = models.FloatField(default=98.5, help_text="AI estimated health score (0-100%)")
    is_online = models.BooleanField(default=True)
    is_eco_mode = models.BooleanField(default=False)
    last_ping_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['asset_type', 'asset_name']
        verbose_name = 'Smart Asset / IoT Device'
        verbose_name_plural = 'Smart Assets / IoT Devices'

    def __str__(self):
        room_str = f" (Room {self.room.room_number})" if self.room else ""
        return f"{self.asset_name}{room_str} [{self.get_asset_type_display()}] - Health: {self.current_health_score:.1f}%"


class TelemetryEvent(models.Model):
    asset = models.ForeignKey(SmartAsset, on_delete=models.CASCADE, related_name='telemetry_records')
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    metric_name = models.CharField(max_length=50) # temperature_c, power_watts, vibration_hz, water_liters
    metric_value = models.FloatField()
    is_anomaly = models.BooleanField(default=False)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['asset', 'metric_name', 'timestamp']),
        ]

    def __str__(self):
        return f"{self.asset.asset_name}: {self.metric_name}={self.metric_value} ({self.timestamp.strftime('%H:%M:%S')})"


class EnergyConsumptionLog(models.Model):
    property = models.ForeignKey('core_enterprise.Property', on_delete=models.CASCADE, related_name='energy_logs', null=True, blank=True)
    date = models.DateField(default=timezone.now)
    total_kwh = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('420.50'))
    total_water_gallons = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('1850.00'))
    hvac_kwh = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('280.00'))
    lighting_kwh = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('90.00'))
    carbon_footprint_kg = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('168.20'))
    ai_saved_kwh = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('45.00'))

    class Meta:
        ordering = ['-date']
        verbose_name = 'Energy Consumption Log'
        verbose_name_plural = 'Energy Consumption Logs'

    def __str__(self):
        return f"Energy Log for {self.date}: {self.total_kwh} kWh ({self.carbon_footprint_kg} kg CO2)"
