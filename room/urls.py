from django.urls import path
from . import views

urlpatterns = [
    path('rooms/', views.RoomListView.as_view(), name='room_list'),
    path('rooms/create/', views.RoomCreateView.as_view(), name='room_create'),
    path('rooms/<int:pk>/', views.RoomDetailView.as_view(), name='room_detail'),
    path('rooms/<int:pk>/edit/', views.RoomUpdateView.as_view(), name='room_edit'),
    
    path('room-types/', views.RoomTypeListView.as_view(), name='roomtype_list'),
    path('room-types/create/', views.RoomTypeCreateView.as_view(), name='roomtype_create'),
    
    path('amenities/', views.AmenityListView.as_view(), name='amenity_list'),
    path('amenities/create/', views.AmenityCreateView.as_view(), name='amenity_create'),
    
    path('floors/', views.FloorListView.as_view(), name='floor_list'),
    path('floors/create/', views.FloorCreateView.as_view(), name='floor_create'),
]
