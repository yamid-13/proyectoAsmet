from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, View
from django.contrib import messages
from appAsmet.teachers.models import CursosTeacher
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.generic import View
from appAsmet.course.forms import CursoRechazoForm  # Asegúrate de crear este formulario


# Vista para listar cursos
class CursoListView(ListView):
    model = CursosTeacher
    template_name = "course/curso_list.html"
    context_object_name = "cursos"
    paginate_by = 10

    def get_queryset(self):
        queryset = CursosTeacher.objects.all()
        query = self.request.GET.get("q")
        estado = self.request.GET.get("estado")
        orden = self.request.GET.get("orden")

        if query:
            queryset = queryset.filter(name__icontains=query)

        if estado == "aprobado":
            queryset = queryset.filter(is_approved=True)
        elif estado == "pendiente":
            queryset = queryset.filter(is_approved=False)

        if orden == "nombre_asc":
            queryset = queryset.order_by("name")
        elif orden == "nombre_desc":
            queryset = queryset.order_by("-name")

        return queryset


# Vista para aprobar un curso
decorators = [login_required]
@method_decorator(decorators, name='dispatch')
class CursoAprobarView(View):
    """
    Vista para aprobar un curso.
    """
    def post(self, request, pk):
        curso = get_object_or_404(CursosTeacher, pk=pk)
        curso.status = "aprobado" 
        curso.save()
        messages.success(request, f'El curso "{curso.name}" ha sido aprobado exitosamente.')
        return redirect('course:curso_list')


# Vista para rechazar un curso
@method_decorator(decorators, name='dispatch')
class CursoRechazarView(View):
    """
    Vista para rechazar un curso con un comentario.
    """

    def get(self, request, pk):
        curso = get_object_or_404(CursosTeacher, pk=pk)
        form = CursoRechazoForm()
        return render(request, 'course/curso_rechazar.html', {'curso': curso, 'form': form})

    def post(self, request, pk):
        curso = get_object_or_404(CursosTeacher, pk=pk)
        form = CursoRechazoForm(request.POST)
        
        if form.is_valid():
            comentario = form.cleaned_data['comentario']
            curso.status = "rechazado"  # Ajusta según tu modelo
            curso.rejection_reason = comentario  # Asegúrate de que tu modelo tenga este campo
            curso.save()

            messages.warning(request, f'El curso "{curso.name}" ha sido rechazado.')
            return redirect('course:curso_list')

        return render(request, 'course/curso_rechazar.html', {'curso': curso, 'form': form})


# Vistas para CRUD de cursos
class CursoCreateView(CreateView):
    model = CursosTeacher
    template_name = "course/curso_form.html"
    fields = ["name", "description", "students_required", "course_image"]
    

class CursoUpdateView(UpdateView):
    model = CursosTeacher
    template_name = "course/curso_form.html"
    fields = ["name", "description", "students_required", "course_image"]
    

class CursoDeleteView(DeleteView):
    model = CursosTeacher
    template_name = "course/curso_confirm_delete.html"
    success_url = reverse_lazy("course:curso_list")