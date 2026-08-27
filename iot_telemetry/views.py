from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages

from .models import SmartAsset, TelemetryEvent, EnergyConsumptionLog


class IoTDashboardView(LoginRequiredMixin, View):
    """
    Smart Hotel & IoT Telemetry Control Grid.
    """
    def get(self, request):
        assets = SmartAsset.objects.select_related('room').all().order_by('asset_type', 'asset_name')
        recent_telemetry = TelemetryEvent.objects.select_related('asset').order_by('-timestamp')[:15]
        latest_energy = EnergyConsumptionLog.objects.order_by('-date').first()

        anomalies_count = assets.filter(current_health_score__lt=85.0).count()
        online_count = assets.filter(is_online=True).count()

        context = {
            'assets': assets,
            'recent_telemetry': recent_telemetry,
            'latest_energy': latest_energy,
            'anomalies_count': anomalies_count,
            'online_count': online_count,
            'total_assets': assets.count(),
        }
        return render(request, 'iot_telemetry/iot_dashboard.html', context)


class IoTEcoModeToggleView(LoginRequiredMixin, View):
    """
    1-Click Eco-Mode Toggle for Energy Optimization.
    """
    def post(self, request, asset_id):
        asset = get_object_or_404(SmartAsset, id=asset_id)
        asset.is_eco_mode = not asset.is_eco_mode
        asset.save(update_fields=['is_eco_mode'])

        status_str = "Enabled" if asset.is_eco_mode else "Disabled"
        messages.success(request, f"Eco-Mode {status_str} for {asset.asset_name}.")
        return redirect('iot_dashboard')
