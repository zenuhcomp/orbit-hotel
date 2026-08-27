from django.urls import path
from . import views

urlpatterns = [
    path('iot/', views.IoTDashboardView.as_view(), name='iot_dashboard'),
    path('iot/asset/<int:asset_id>/toggle-eco/', views.IoTEcoModeToggleView.as_view(), name='iot_toggle_eco'),
]
