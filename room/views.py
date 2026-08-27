from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import CreateView, ListView, DetailView, UpdateView
from django.urls import reverse_lazy
from django.utils import timezone
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db.models import Q
from .models import Room, RoomType, Floor, Amenity
from .forms import RoomForm, RoomTypeForm, FloorForm, AmenityForm


class RoomListView(LoginRequiredMixin, ListView):
    model = Room
    context_object_name = "rooms"
    paginate_by = 12
    template_name = "room/room_list.html"

    def get_queryset(self):
        qs = Room.objects.select_related('room_type', 'floor').prefetch_related('amenities').all()
        q = self.request.GET.get('q')
        status = self.request.GET.get('status')
        room_type = self.request.GET.get('room_type')
        floor = self.request.GET.get('floor')

        if q:
            qs = qs.filter(Q(room_number__icontains=q) | Q(description__icontains=q))
        if status:
            qs = qs.filter(status=status)
        if room_type:
            qs = qs.filter(room_type_id=room_type)
        if floor:
            qs = qs.filter(floor_id=floor)

        return qs.order_by('room_number')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['room_types'] = RoomType.objects.all()
        context['floors'] = Floor.objects.all()
        context['status_choices'] = Room.STATUS_CHOICES
        context['selected_status'] = self.request.GET.get('status', '')
        context['selected_room_type'] = self.request.GET.get('room_type', '')
        context['selected_floor'] = self.request.GET.get('floor', '')
        context['search_query'] = self.request.GET.get('q', '')
        return context


class RoomDetailView(LoginRequiredMixin, DetailView):
    model = Room
    template_name = "room/room_detail.html"
    context_object_name = "room"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate() if hasattr(timezone, 'localdate') else timezone.now().date()
        context['upcoming_reservations'] = self.object.reservations.filter(
            check_out_date__gte=today
        ).exclude(status='CANCELLED').order_by('check_in_date')[:10]
        context['recent_housekeeping'] = self.object.housekeeping_tasks.all()[:5]
        context['recent_maintenance'] = self.object.maintenance_tickets.all()[:5]
        return context


class RoomCreateView(LoginRequiredMixin, CreateView):
    model = Room
    form_class = RoomForm
    template_name = "form.html"
    success_url = reverse_lazy('room_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Create New Room"
        return context

    def form_valid(self, form):
        messages.success(self.request, f"Room {form.cleaned_data['room_number']} created successfully.")
        return super().form_valid(form)


class RoomUpdateView(LoginRequiredMixin, UpdateView):
    model = Room
    form_class = RoomForm
    template_name = "form.html"
    success_url = reverse_lazy('room_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = f"Edit Room {self.object.room_number}"
        return context

    def form_valid(self, form):
        messages.success(self.request, f"Room {form.cleaned_data['room_number']} updated successfully.")
        return super().form_valid(form)


class RoomTypeListView(LoginRequiredMixin, ListView):
    model = RoomType
    template_name = "room/roomtype_list.html"
    context_object_name = "room_types"


class RoomTypeCreateView(LoginRequiredMixin, CreateView):
    model = RoomType
    form_class = RoomTypeForm
    template_name = "form.html"
    success_url = reverse_lazy('roomtype_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Add Room Category / Type"
        return context


class AmenityListView(LoginRequiredMixin, ListView):
    model = Amenity
    template_name = "room/amenity_list.html"
    context_object_name = "amenities"


class AmenityCreateView(LoginRequiredMixin, CreateView):
    model = Amenity
    form_class = AmenityForm
    template_name = "form.html"
    success_url = reverse_lazy('amenity_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Add Room Amenity / Facility"
        return context


class FloorListView(LoginRequiredMixin, ListView):
    model = Floor
    template_name = "room/floor_list.html"
    context_object_name = "floors"


class FloorCreateView(LoginRequiredMixin, CreateView):
    model = Floor
    form_class = FloorForm
    template_name = "form.html"
    success_url = reverse_lazy('floor_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Add Hotel Floor"
        return context
