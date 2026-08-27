from django.urls import path
from . import views

urlpatterns = [
    path('distribution/channels/', views.ChannelManagerDashboardView.as_view(), name='channel_dashboard'),
    path('distribution/channels/<int:channel_id>/sync/', views.ChannelSyncActionView.as_view(), name='channel_sync'),
    path('book/', views.DirectBookingPortalView.as_view(), name='book_direct'),
]
