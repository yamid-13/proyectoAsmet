from django.contrib.auth.models import User
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_control
from .forms import UserForm
from appAsmet.models import CustomUser
from django.db.models import Q  # Para búsquedas más avanzadas
from django.http import Http404  # Para manejar errores de búsqueda


# Mixin para aplicar decoradores a vistas basadas en clases
@method_decorator([login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)], name='dispatch')
class UserListView(ListView):
    model = CustomUser
    template_name = 'user/user_list.html'
    context_object_name = 'users'
    paginate_by = 10  # Si deseas agregar paginación

    def get_queryset(self):
        try:
            queryset = super().get_queryset()
            query = self.request.GET.get('q')  # Obtén el término de búsqueda
            if query:
                queryset = queryset.filter(
                    Q(username__icontains=query) |
                    Q(first_name__icontains=query) |
                    Q(last_name__icontains=query) |
                    Q(email__icontains=query)
                )
            return queryset
        except Exception as e:
            # Maneja el error (puedes registrar el error o mostrar un mensaje específico)
            raise Http404("Ocurrió un error al intentar buscar usuarios. Por favor, inténtalo nuevamente.") from e

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')  # Para mostrar el término en el input
        return context
    
    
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




    