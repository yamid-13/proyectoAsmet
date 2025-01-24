from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_control
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from appAsmet.models import Curso
from django.db.models import Q
from django.http import Http404
from .forms import CursoForm


# Aplicar decoradores a vistas basadas en clases
decorators = [login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)]


@method_decorator(decorators, name='dispatch')
class CursoListView(ListView):
    model = Curso
    template_name = 'course/curso_list.html'
    context_object_name = 'cursos'
    paginate_by = 2

    def get_queryset(self):
        try:
            queryset = super().get_queryset().order_by('nombre')
            query = self.request.GET.get('q')
            if query:
                queryset = queryset.filter(
                    Q(nombre__icontains=query) |
                    Q(descripcion__icontains=query) 
                   
                )
            return queryset
        except Exception as e:
            raise Http404("Ocurrió un error al intentar buscar cursos.") from e
        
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

    