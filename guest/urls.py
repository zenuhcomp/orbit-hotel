from django.urls import path
from . import views

urlpatterns = [
    path('guests/', views.GuestListView.as_view(), name='guest_list'),
    path('guests/create/', views.GuestCreateView.as_view(), name='guest_create'),
    path('guests/<int:pk>/', views.GuestDetailView.as_view(), name='guest_detail'),
    path('guests/<int:pk>/edit/', views.GuestUpdateView.as_view(), name='guest_edit'),
]
