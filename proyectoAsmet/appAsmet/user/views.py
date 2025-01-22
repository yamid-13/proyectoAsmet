from django.contrib.auth.models import User
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_control
from .forms import UserForm
from appAsmet.models import CustomUser


# Mixin para aplicar decoradores a vistas basadas en clases
@method_decorator([login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)], name='dispatch')
class UserListView(ListView):
    model = CustomUser
    template_name = 'user/user_list.html'
    context_object_name = 'users'
    

@method_decorator([login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)], name='dispatch')
class UserCreateView(CreateView):
    form_class = UserForm
    template_name = 'user/user_form.html'
    success_url = reverse_lazy('user:user_list')


@method_decorator([login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)], name='dispatch')
class UserUpdateView(UpdateView):
    model = CustomUser
    template_name = 'user/user_form.html'
    fields = ['username', 'first_name', 'last_name', 'email', 'is_staff', 'is_active']
    success_url = reverse_lazy('user:user_list')


@method_decorator([login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)], name='dispatch')
class UserDeleteView(DeleteView):
    model = CustomUser
    template_name = 'user/user_confirm_delete.html'
    success_url = reverse_lazy('user:user_list')




    