from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_control
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.db.models import Q
from django.http import Http404
from appAsmet.teachers.models import CursosTeacher
from .forms import CursoForm # Asegúrate de que el formulario sea compatible con CursosTeacher

# Decoradores para requerir inicio de sesión y deshabilitar caché
decorators = [login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)]

@method_decorator(decorators, name='dispatch')
class CursoListView(ListView):
    model = CursosTeacher
    template_name = 'course/curso_list.html'
    context_object_name = 'cursos'
    paginate_by = 5

    def get_queryset(self):
        try:
            queryset = super().get_queryset()
            query = self.request.GET.get('q', '').strip()
            con_imagen = self.request.GET.get('con_imagen', '').strip()
            orden = self.request.GET.get('orden', '').strip()

            if query:
                queryset = queryset.filter(
                    Q(name__icontains=query) |
                    Q(description__icontains=query)
                )

            if con_imagen == 'yes':
                queryset = queryset.filter(course_image__isnull=False).exclude(course_image='')
            elif con_imagen == 'no':
                queryset = queryset.filter(Q(course_image__isnull=True) | Q(course_image=''))

            orden_opciones = {
                'nombre_asc': 'name',
                'nombre_desc': '-name',
            }
            if orden in orden_opciones:
                queryset = queryset.order_by(orden_opciones[orden])
            else:
                queryset = queryset.order_by('name')

            return queryset
        except Exception as e:
            print(f"Error al filtrar o ordenar los cursos: {e}")
            raise Http404("Ocurrió un error al intentar buscar cursos.") from e

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '').strip()
        context['con_imagen'] = self.request.GET.get('con_imagen', '').strip()
        context['orden'] = self.request.GET.get('orden', '').strip()
        return context

@method_decorator(decorators, name='dispatch')
class CursoCreateView(CreateView):
    model = CursosTeacher
    form_class = CursoForm # Asegúrate de que CursoForm sea compatible con CursosTeacher
    template_name = 'course/curso_form.html'
    success_url = reverse_lazy('course:curso_list')

@method_decorator(decorators, name='dispatch')
class CursoUpdateView(UpdateView):
    model = CursosTeacher
    form_class = CursoForm
    template_name = 'course/curso_form.html'
    success_url = reverse_lazy('course:curso_list')

@method_decorator(decorators, name='dispatch')
class CursoDeleteView(DeleteView):
    model = CursosTeacher
    template_name = 'course/curso_confirm_delete.html'
    success_url = reverse_lazy('course:curso_list')
