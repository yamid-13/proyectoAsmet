from django.contrib.auth.models import User
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_control
from django.db.models import Q
from django.http import Http404
from .forms import UserForm
from appAsmet.models import CustomUser

# Mixin para aplicar decoradores a vistas basadas en clases
@method_decorator([login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)], name='dispatch')
class UserListView(ListView):
    model = CustomUser
    template_name = 'user/user_list.html'
    context_object_name = 'users'
    paginate_by = 5

    def get_queryset(self):
        try:
            # Base queryset
            queryset = super().get_queryset().order_by('username')
            
            # Filtros desde la URL
            query = self.request.GET.get('q')
            role = self.request.GET.get('role')
            status = self.request.GET.get('status')
            
            # Aplicar filtro de búsqueda
            if query:
                queryset = queryset.filter(
                    Q(username__icontains=query) |
                    Q(first_name__icontains=query) |
                    Q(last_name__icontains=query) |
                    Q(email__icontains=query)
                )
            
            # Filtro por rol (suponiendo que tienes un campo 'role' en tu modelo)
            if role:
                queryset = queryset.filter(role=role)
            
            # Filtro por estado activo/inactivo
            if status == 'active':
                queryset = queryset.filter(is_active=True)
            elif status == 'inactive':
                queryset = queryset.filter(is_active=False)
            
            return queryset
        except Exception as e:
            raise Http404("Error al filtrar usuarios.") from e
        
    def get_context_data(self, **kwargs):
        try:
            # Obtén el contexto base de la vista
            context = super().get_context_data(**kwargs)
            # Agrega el término de búsqueda al contexto
            context['query'] = self.request.GET.get('q', '')
            return context
        except Exception as e:
            # Maneja errores y muestra un mensaje en la consola para depuración
            print(f"Error en get_context_data: {e}")
            # Puedes agregar una clave en el contexto con un mensaje de error
            context = {}
            context['error'] = "Hubo un error al procesar los datos."
            return context
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        context['role'] = self.request.GET.get('role', '')
        context['status'] = self.request.GET.get('status', '')
        return context

       
    
    

@method_decorator([login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)], name='dispatch')
class UserCreateView(CreateView):
    form_class = UserForm
    template_name = 'user/user_form.html'
    success_url = reverse_lazy('user:user_list')

    def form_invalid(self, form):
        # Manejo de errores de validación si es necesario
        return super().form_invalid(form)

@method_decorator([login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)], name='dispatch')
class UserUpdateView(UpdateView):
    model = CustomUser
    form_class = UserForm  # Reutilizar el formulario con validaciones
    template_name = 'user/user_form.html'
    success_url = reverse_lazy('user:user_list')

    def form_invalid(self, form):
        # Manejo de errores de validación si es necesario
        return super().form_invalid(form)

@method_decorator([login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)], name='dispatch')
class UserDeleteView(DeleteView):
    model = CustomUser
    template_name = 'user/user_confirm_delete.html'
    success_url = reverse_lazy('user:user_list')