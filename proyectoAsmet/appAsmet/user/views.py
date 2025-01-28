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


# Vista que lista a todos los usuarios. Permite aplicar filtros por nombre, rol y estado (activo/inactivo).
# Se implementa paginación para mostrar los resultados de manera más eficiente.
@method_decorator([login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)], name='dispatch')
class UserListView(ListView):
    """
    Vista que muestra la lista de usuarios registrados en el sistema.
    Permite filtrar la lista de usuarios por nombre (username, first_name, last_name), 
    correo electrónico, rol y estado (activo o inactivo).
    Se utiliza paginación para mostrar un número limitado de usuarios por página.
    """
    model = CustomUser
    template_name = 'user/user_list.html'
    context_object_name = 'users'
    paginate_by = 5

    def get_queryset(self):
        """
        Recupera el conjunto de usuarios con base en los filtros proporcionados a través de la URL.
        Filtra los usuarios por nombre, rol, estado (activo o inactivo).
        """
        try:
            # Obtiene la lista base de usuarios ordenados por nombre de usuario
            queryset = super().get_queryset().order_by('username')
            
            # Filtra por términos de búsqueda (nombre, correo, etc.)
            query = self.request.GET.get('q')
            role = self.request.GET.get('role')
            status = self.request.GET.get('status')
            
            if query:
                queryset = queryset.filter(
                    Q(username__icontains=query) |
                    Q(first_name__icontains=query) |
                    Q(last_name__icontains=query) |
                    Q(email__icontains=query)
                )
            
            # Filtro por rol
            if role:
                queryset = queryset.filter(role=role)
            
            # Filtro por estado (activo o inactivo)
            if status == 'active':
                queryset = queryset.filter(is_active=True)
            elif status == 'inactive':
                queryset = queryset.filter(is_active=False)
            
            return queryset
        except Exception as e:
            raise Http404("Error al filtrar usuarios.") from e
        
    def get_context_data(self, **kwargs):
        """
        Extiende el contexto para incluir los valores de los filtros en la plantilla.
        Incluye los filtros de búsqueda y estado para mostrarlos en el formulario de la vista.
        """
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        context['role'] = self.request.GET.get('role', '')
        context['status'] = self.request.GET.get('status', '')
        return context


# Vista para crear un nuevo usuario. Utiliza un formulario que valida los datos y luego redirige a la lista de usuarios.
# Solo los usuarios autenticados y con permisos adecuados pueden acceder a esta vista.
@method_decorator([login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)], name='dispatch')
class UserCreateView(CreateView):
    """
    Vista para crear un nuevo usuario en el sistema. Utiliza el formulario 'UserForm' para capturar los datos 
    del nuevo usuario, incluyendo el nombre de usuario, correo electrónico y rol. 
    Después de una creación exitosa, redirige a la lista de usuarios.
    """
    form_class = UserForm
    template_name = 'user/user_form.html'
    success_url = reverse_lazy('user:user_list')

    def form_invalid(self, form):
        """
        Maneja el caso en el que el formulario es inválido. Permite personalizar la respuesta cuando 
        el formulario no pasa las validaciones.
        """
        return super().form_invalid(form)


# Vista para editar los datos de un usuario existente. Permite actualizar el perfil de un usuario en el sistema.
# Requiere permisos de autenticación y validación de datos en el formulario.
@method_decorator([login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)], name='dispatch')
class UserUpdateView(UpdateView):
    """
    Vista para actualizar la información de un usuario existente en el sistema.
    Utiliza el formulario 'UserForm' para permitir la modificación de campos como 
    el nombre, correo electrónico y rol. Después de la actualización, redirige a la lista de usuarios.
    """
    model = CustomUser
    form_class = UserForm
    template_name = 'user/user_form.html'
    success_url = reverse_lazy('user:user_list')

    def form_invalid(self, form):
        """
        Maneja el caso en el que el formulario es inválido. Permite personalizar la respuesta 
        cuando el formulario no pasa las validaciones al actualizar un usuario.
        """
        return super().form_invalid(form)


# Vista para eliminar un usuario del sistema. La eliminación requiere confirmación antes de realizarse.
# Después de la eliminación exitosa, se redirige a la lista de usuarios.
@method_decorator([login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)], name='dispatch')
class UserDeleteView(DeleteView):
    """
    Vista para eliminar un usuario del sistema. Antes de eliminar, se muestra una página de confirmación 
    donde el administrador puede confirmar o cancelar la eliminación del usuario. 
    Después de la eliminación, redirige a la lista de usuarios.
    """
    model = CustomUser
    template_name = 'user/user_confirm_delete.html'
    success_url = reverse_lazy('user:user_list')
