from django.contrib.auth.models import User
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from .forms import UserForm

class UserListView(ListView):
    model = User
    template_name = 'user/user_list.html'
    context_object_name = 'users'

class UserCreateView(CreateView):
    form_class = UserForm
    template_name = 'user/user_form.html'
    success_url = reverse_lazy('user:user_list')

class UserUpdateView(UpdateView):
    model = User
    template_name = 'user/user_form.html'
    fields = ['username', 'first_name', 'last_name', 'email', 'is_staff', 'is_active']
    success_url = reverse_lazy('user:user_list')

class UserDeleteView(DeleteView):
    model = User
    template_name = 'user/user_confirm_delete.html'
    success_url = reverse_lazy('user:user_list')