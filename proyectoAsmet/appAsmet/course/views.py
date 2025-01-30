from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_control
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from appAsmet.models import Curso
from django.db.models import Q
from django.http import Http404
from .forms import CursoForm

# Lista de decoradores para requerir inicio de sesión y deshabilitar el cacheo en las vistas
decorators = [login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)]

# Vista basada en clase para mostrar una lista de cursos
@method_decorator(decorators, name='dispatch')
class CursoListView(ListView):
    model = Curso
    template_name = 'course/curso_list.html'
    context_object_name = 'cursos'
    paginate_by = 5

    def get_queryset(self):
        """
        Obtiene el conjunto de cursos filtrado por los parámetros de búsqueda 
        enviados a través de la URL (como nombre, duración, imagen, etc.).
        También se encarga de la ordenación de los resultados.
        """
        try:
            queryset = super().get_queryset()
            query = self.request.GET.get('q', '').strip()
            duracion_min = self.request.GET.get('duracion_min', '').strip()
            duracion_max = self.request.GET.get('duracion_max', '').strip()
            con_imagen = self.request.GET.get('con_imagen', '').strip()
            orden = self.request.GET.get('orden', '').strip()

            # Filtrar por texto de búsqueda en nombre o descripción
            if query:
                queryset = queryset.filter(
                    Q(nombre__icontains=query) |
                    Q(descripcion__icontains=query)
                )

            # Filtrar por duración mínima y máxima
            if duracion_min.isdigit():
                queryset = queryset.filter(duracion__gte=int(duracion_min))
            if duracion_max.isdigit():
                queryset = queryset.filter(duracion__lte=int(duracion_max))

            # Filtrar por cursos con o sin imagen
            if con_imagen == 'yes':
                queryset = queryset.filter(imagen__isnull=False).exclude(imagen='')
            elif con_imagen == 'no':
                queryset = queryset.filter(Q(imagen__isnull=True) | Q(imagen=''))

            # Ordenar resultados según el parámetro 'orden'
            orden_opciones = {
                'nombre_asc': 'nombre',
                'nombre_desc': '-nombre',
                'duracion_asc': 'duracion',
                'duracion_desc': '-duracion',
            }
            if orden in orden_opciones:
                queryset = queryset.order_by(orden_opciones[orden])
            else:
                queryset = queryset.order_by('nombre')  # Orden por defecto

            return queryset

        except Exception as e:
            # Manejo de errores: registra el error y lanza una excepción 404 personalizada
            print(f"Error al filtrar o ordenar los cursos: {e}")
            raise Http404("Ocurrió un error al intentar buscar cursos.") from e

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Pasar los filtros actuales al contexto
        context['query'] = self.request.GET.get('q', '').strip()
        context['duracion_min'] = self.request.GET.get('duracion_min', '').strip()
        context['duracion_max'] = self.request.GET.get('duracion_max', '').strip()
        context['con_imagen'] = self.request.GET.get('con_imagen', '').strip()
        context['orden'] = self.request.GET.get('orden', '').strip()
        return context

# Vista para crear un nuevo curso.
@method_decorator(decorators, name='dispatch')
class CursoCreateView(CreateView):
    form_class = CursoForm
    template_name = 'course/curso_form.html'
    success_url = reverse_lazy('course:curso_list')

# Vista para editar un curso existente.
@method_decorator(decorators, name='dispatch')
class CursoUpdateView(UpdateView):
    model = Curso
    form_class = CursoForm
    template_name = 'course/curso_form.html'
    success_url = reverse_lazy('course:curso_list')

# Vista para eliminar un curso existente.
@method_decorator(decorators, name='dispatch')
class CursoDeleteView(DeleteView):
    model = Curso
    template_name = 'course/curso_confirm_delete.html'
    success_url = reverse_lazy('course:curso_list')
