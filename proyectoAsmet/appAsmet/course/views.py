from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_control
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from appAsmet.models import Curso
from django.db.models import Q
from django.http import Http404
from .forms import CursoForm

decorators = [login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)]

@method_decorator(decorators, name='dispatch')
class CursoListView(ListView):
    model = Curso
    template_name = 'course/curso_list.html'
    context_object_name = 'cursos'
    paginate_by = 2

    def get_queryset(self):
        try:
            queryset = super().get_queryset()
            query = self.request.GET.get('q')
            duracion_min = self.request.GET.get('duracion_min')
            duracion_max = self.request.GET.get('duracion_max')
            con_imagen = self.request.GET.get('con_imagen')
            orden = self.request.GET.get('orden')  # Nuevo campo para ordenación

            # Filtrar por texto
            if query:
                queryset = queryset.filter(
                    Q(nombre__icontains=query) |
                    Q(descripcion__icontains=query)
                )

            # Filtrar por duración mínima y máxima
            if duracion_min:
                queryset = queryset.filter(duracion__gte=duracion_min)
            if duracion_max:
                queryset = queryset.filter(duracion__lte=duracion_max)

            # Filtrar por cursos con o sin imagen
            if con_imagen == 'yes':
                queryset = queryset.filter(imagen__isnull=False)  # Con imagen
            elif con_imagen == 'no':
                queryset = queryset.filter(imagen__isnull=True)  # Sin imagen

            # Ordenar resultados
            if orden == 'nombre_asc':
                queryset = queryset.order_by('nombre')
            elif orden == 'nombre_desc':
                queryset = queryset.order_by('-nombre')
            elif orden == 'duracion_asc':
                queryset = queryset.order_by('duracion')
            elif orden == 'duracion_desc':
                queryset = queryset.order_by('-duracion')
            else:
                queryset = queryset.order_by('nombre')  # Orden por defecto

            return queryset
        except Exception as e:
            raise Http404("Ocurrió un error al intentar buscar cursos.") from e
        
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Agregar filtros al contexto
        context['query'] = self.request.GET.get('q', '')
        context['duracion_min'] = self.request.GET.get('duracion_min', '')
        context['duracion_max'] = self.request.GET.get('duracion_max', '')
        context['con_imagen'] = self.request.GET.get('con_imagen', '')
        context['orden'] = self.request.GET.get('orden', '')
        return context
                

@method_decorator(decorators, name='dispatch')
class CursoCreateView(CreateView):
    form_class = CursoForm
    template_name = 'course/curso_form.html'
    success_url = reverse_lazy('course:curso_list')


@method_decorator(decorators, name='dispatch')
class CursoUpdateView(UpdateView):
    model = Curso
    form_class = CursoForm
    template_name = 'course/curso_form.html'
    success_url = reverse_lazy('course:curso_list')
    

@method_decorator(decorators, name='dispatch')
class CursoDeleteView(DeleteView):
    model = Curso
    template_name = 'course/curso_confirm_delete.html'
    success_url = reverse_lazy('course:curso_list')

    