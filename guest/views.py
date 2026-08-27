from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import CreateView, ListView, DetailView, UpdateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db.models import Q
from .models import Guest
from .forms import GuestForm


class GuestCreateView(LoginRequiredMixin, CreateView):
    model = Guest
    form_class = GuestForm
    template_name = "form.html"
    success_url = reverse_lazy('guest_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Register New Guest"
        return context

    def form_valid(self, form):
        messages.success(self.request, f"Guest {form.instance.get_full_name()} registered successfully.")
        return super().form_valid(form)


class GuestUpdateView(LoginRequiredMixin, UpdateView):
    model = Guest
    form_class = GuestForm
    template_name = "form.html"
    success_url = reverse_lazy('guest_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = f"Edit Guest: {self.object.get_full_name()}"
        return context

    def form_valid(self, form):
        messages.success(self.request, f"Guest {form.instance.get_full_name()} updated successfully.")
        return super().form_valid(form)


class GuestListView(LoginRequiredMixin, ListView):
    model = Guest
    context_object_name = "guests"
    paginate_by = 15
    template_name = "guest/guest_list.html"

    def get_queryset(self):
        qs = Guest.objects.all()
        q = self.request.GET.get('q')
        vip = self.request.GET.get('vip')
        if q:
            qs = qs.filter(
                Q(first_name__icontains=q) |
                Q(last_name__icontains=q) |
                Q(email__icontains=q) |
                Q(phone_number__icontains=q) |
                Q(government_id__icontains=q)
            )
        if vip == '1':
            qs = qs.filter(vip_status=True)
        return qs.order_by('-id')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('q', '')
        context['vip_filter'] = self.request.GET.get('vip', '')
        return context


class GuestDetailView(LoginRequiredMixin, DetailView):
    model = Guest
    template_name = "guest/guest_detail.html"
    context_object_name = "guest"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['reservations'] = self.object.reservations.select_related('room').order_by('-check_in_date')
        context['invoices'] = self.object.invoices.order_by('-issue_date')
        return context
