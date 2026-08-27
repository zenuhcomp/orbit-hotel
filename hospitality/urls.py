from django.urls import path
from . import views

urlpatterns = [
    path('dining/', views.DiningTableView.as_view(), name='dining_pos'),
    path('events/', views.EventBookingListView.as_view(), name='events_list'),
    path('loyalty/', views.LoyaltyDashboardView.as_view(), name='loyalty_dashboard'),
    path('guests/<int:pk>/360/', views.Guest360DetailView.as_view(), name='guest_360'),
]
