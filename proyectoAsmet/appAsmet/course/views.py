from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, View
from django.contrib import messages
from appAsmet.teachers.models import CursosTeacher, StudentCourseEnrollment
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.generic import View
from appAsmet.course.forms import CursoRechazoForm  # Asegúrate de crear este formulario
from django.http import Http404, JsonResponse
from django.views.generic import DetailView


# Vista para listar cursos, esta vista permite filtrar los cursos en el dashboard del admin
class CursoListView(ListView):
    model = CursosTeacher
    template_name = "course/curso_list.html"
    context_object_name = "cursos"
    paginate_by = 3

    def get_queryset(self):
        queryset = CursosTeacher.objects.all()
        query = self.request.GET.get("q")
        estado = self.request.GET.get("estado")
        orden = self.request.GET.get("orden")

        if query:
            queryset = queryset.filter(name__icontains=query)

        # Filtros por estado (aprobado, pendiente, rechazado)
        if estado == "aprobado":
            queryset = queryset.filter(status="aprobado")
        elif estado == "pendiente":
            queryset = queryset.filter(status="pendiente")
        elif estado == "rechazado":
            queryset = queryset.filter(status="rechazado")

        # Filtros por orden
        if orden == "nombre_asc":
            queryset = queryset.order_by("name")
        elif orden == "nombre_desc":
            queryset = queryset.order_by("-name")

        return queryset


class ApprovedCoursesListView(ListView):
    """
    vista para ver listado de los cursos con con el total de estudiantes inscritos en cada curso.
    """
    model = CursosTeacher
    template_name = 'course/approved_courses_list.html'
    context_object_name = 'courses'

    def get_queryset(self):
        return CursosTeacher.objects.filter(status='aprobado')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        for course in context['courses']:
            course.num_students = course.enrollments.count()
        return context
    
  
    
class CourseDetailView(DetailView):
    """
    Vista para mostrar los estudiantes inscritos en determinado curso.
    """
    model = CursosTeacher
    template_name = 'course/course_detail.html' 

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtener el curso actual
        course = self.get_object()

        # Obtener los estudiantes inscritos en este curso
        enrolled_students = StudentCourseEnrollment.objects.filter(course=course).select_related('student')

        # Añadir los estudiantes al contexto
        context['enrolled_students'] = enrolled_students
        
        return context
    

class DesinscripcionView(View):
    """
    Vista para desinscribir a un estudiante de un curso.
    """

    def post(self, request, enrollment_id):
        # Obtén la inscripción usando el ID
        enrollment = get_object_or_404(StudentCourseEnrollment, id=enrollment_id)

        # Verifica que el curso pertenece al docente logueado
        if enrollment.course.teacher.user != request.user:
            raise Http404("No autorizado para realizar esta acción")

        # Eliminar la inscripción
        enrollment.delete()

        # Mensaje de éxito después de la desinscripción
        messages.success(request, f"{enrollment.student.username} {enrollment.student.get_full_name()} se ha desinscrito del curso {enrollment.course.name} exitosamente.")

        # Redirigir al detalle del curso
        return redirect('course:view_course_details', pk=enrollment.course.pk)



# Vista para aprobar un curso rol admin
decorators = [login_required]
@method_decorator(decorators, name='dispatch')
class CursoAprobarView(View):
    """
    Vista para aprobar un curso rol admin.
    """
    def post(self, request, pk):
        curso = get_object_or_404(CursosTeacher, pk=pk)
        curso.status = "aprobado"  # Cambiar el estado a aprobado
        curso.save()
        
        # Mensaje de éxito
        messages.success(request, f'El curso "{curso.name}" ha sido aprobado exitosamente.')
        
        # Redirigir a la lista de cursos
        return redirect('course:curso_list')
    

# Vista para confirmar la aprobación del curso rol admin
@method_decorator(decorators, name='dispatch')
class CursoAprobarConfirmarView(View):
    """
    Vista para confirmar la aprobación de un curso.
    """
    def get(self, request, pk):
        curso = get_object_or_404(CursosTeacher, pk=pk)
        
        # Renderizamos la plantilla de confirmación
        return render(request, 'course/curso_aprobar_confirmar.html', {'curso': curso})

    def post(self, request, pk):
        curso = get_object_or_404(CursosTeacher, pk=pk)
        
        # Actualizamos el estado del curso a 'aprobado'
        curso.status = 'aprobado'
        curso.is_approved = True
        curso.save()

        # Enviar mensaje de éxito
        messages.success(request, f'El curso "{curso.name}" ha sido aprobado exitosamente.')
        
        # Redirigir a la lista de cursos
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
            curso.reject_reason = comentario  # Asegúrate de que tu modelo tenga este campo
            curso.save()

            messages.warning(request, f'El curso "{curso.name}" ha sido rechazado.')
            return redirect('course:curso_list')

        return render(request, 'course/curso_rechazar.html', {'curso': curso, 'form': form})


# Vistas para CRUD de cursos rol teacher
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
    

@method_decorator(login_required, name='dispatch')
class RegisterCourseStudentView(View):
    """
    Vista para manejar la inscripción de un estudiante a un curso.
    """

    def post(self, request, *args, **kwargs):
        course_id = request.POST.get('course_id')
        course = CursosTeacher.objects.filter(id=course_id, status="aprobado").first()

        if not course:
            return JsonResponse({"error": "El curso no está disponible o no existe."}, status=400)

        # Verificar si el estudiante ya está inscrito
        existing_enrollment = StudentCourseEnrollment.objects.filter(student=request.user, course=course).exists()
        if existing_enrollment:
            return JsonResponse({"error": "Ya estás inscrito en este curso."}, status=400)

        # Registrar la inscripción
        enrollment = StudentCourseEnrollment.objects.create(student=request.user, course=course)
        return JsonResponse({"message": "Inscripción exitosa.", "enrollment_id": enrollment.id}, status=200)