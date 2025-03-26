import logging
from venv import logger
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, View
from django.contrib import messages
from appAsmet.teachers.models import CourseSchedule, CursosTeacher, StudentCourseEnrollment
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.generic import View
from appAsmet.course.forms import CursoRechazoForm  # Asegúrate de crear este formulario
from django.http import Http404, JsonResponse
from django.views.generic import DetailView
from django.db.models import Count
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from appAsmet.course.forms import CourseScheduleForm
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.views.generic import ListView
from django.db.models import Count
from django.core.exceptions import ObjectDoesNotExist


# Vista para listar cursos, esta vista permite filtrar los cursos en el dashboard del admin
class CursoListView(ListView):
    model = CursosTeacher
    template_name = "course/curso_list.html"
    context_object_name = "cursos"
    paginate_by = 3

    def get_queryset(self):
        queryset = CursosTeacher.objects.all().order_by("created_at")  # Asegura un orden
        query = self.request.GET.get("q")
        estado = self.request.GET.get("estado")
        orden = self.request.GET.get("orden")

        if query:
            queryset = queryset.filter(name__icontains=query)

        # Filtros por estado
        if estado == "aprobado":
            queryset = queryset.filter(status="aprobado")
        elif estado == "pendiente":
            queryset = queryset.filter(status="pendiente")
        elif estado == "rechazado":
            queryset = queryset.filter(status="rechazado")

        # Aplicar orden si se selecciona en los filtros
        if orden == "nombre_asc":
            queryset = queryset.order_by("name")
        elif orden == "nombre_desc":
            queryset = queryset.order_by("-name")

        return queryset


class ApprovedCoursesListView(LoginRequiredMixin, ListView):
    model = CursosTeacher
    template_name = 'course/approved_courses_list.html'
    context_object_name = 'courses'
    #permission_required = 'teachers.view_cursosteacher'

    def get_queryset(self):
        try:
            return CursosTeacher.objects.filter(
                status='aprobado',
                teacher__user=self.request.user
            ).annotate(num_students=Count('enrollments')).select_related('teacher').prefetch_related('enrollments')
        except ObjectDoesNotExist:
            logger.warning(f"No se encontraron cursos aprobados para el usuario {self.request.user}.")
            return CursosTeacher.objects.none()
        except Exception as e:
            logger.error(f"Error al obtener los cursos para {self.request.user}: {str(e)}")
            return CursosTeacher.objects.none()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        for course in context.get('courses', []):
            setattr(course, 'can_manage_course', course.num_students >= 10)
        return context

    def handle_no_permission(self):
        messages.error(self.request, "No tienes permiso para ver esta página.")
        return redirect('dashboard:teacher_dashboard') 
   
    
class CourseDetailView(DetailView):
    """
    Vista para mostrar los estudiantes inscritos en determinado curso rol teacher dashboard_teacher.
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
    Vista para desinscribir a un estudiante de un curso rol teacher dashboard_teacher.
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
    Vista para confirmar la aprobación de un curso rol admin.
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
    
    
@method_decorator(login_required, name="dispatch")
class RegisterCourseStudentView(View):
    
    def post(self, request, *args, **kwargs): 

        course_id = request.POST.get("course_id")

        course = CursosTeacher.objects.filter(id=course_id, status="aprobado").first()
        if not course:
            return JsonResponse({"status": "error", "message": "El curso no está disponible o no existe."})

        if StudentCourseEnrollment.objects.filter(student=request.user, course=course).exists():
            return JsonResponse({"status": "warning", "message": "Ya estás inscrito en este curso."})

        try:
            StudentCourseEnrollment.objects.create(student=request.user, course=course)
            return JsonResponse({"status": "success", "message": "¡Inscripción exitosa!"})
        except Exception as e:
            return JsonResponse({"status": "error", "message": "Error al inscribirse."})


class MisCursosView(LoginRequiredMixin, ListView):
    """
    Vista para que el estudiante pueda ver los cursos a los que se a inscrito.
    """
    model = StudentCourseEnrollment
    template_name = "course/mis_cursos.html"
    context_object_name = "cursos_inscritos"

    def get_queryset(self):
        """Filtrar cursos solo del usuario autenticado"""
        return StudentCourseEnrollment.objects.filter(student=self.request.user)
    

class CourseDetailStudentView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = StudentCourseEnrollment
    template_name = "course/course_detail_student.html"
    context_object_name = "enrollment"

    def test_func(self):
        """Permite el acceso solo a los estudiantes que están inscritos en el curso."""
        enrollment = self.get_object()
        return enrollment.student == self.request.user
    
    
class CourseScheduleView(LoginRequiredMixin, View):
    """
    Vista para gestionar el horario del curso.
    """
    template_name = 'course/course_schedule.html'

    def get(self, request, curso_id):
        course = get_object_or_404(CursosTeacher, id=curso_id, teacher__user=request.user)
        schedule = CourseSchedule.objects.filter(course=course)
        form = CourseScheduleForm()
        return render(request, self.template_name, {'course': course, 'schedule': schedule, 'form': form})

    def post(self, request, curso_id):
        course = get_object_or_404(CursosTeacher, id=curso_id, teacher__user=request.user)
        form = CourseScheduleForm(request.POST)
        if form.is_valid():
            schedule = form.save(commit=False)
            schedule.course = course
            schedule.save()
            return redirect('course:course_schedule', curso_id=course.id)
        schedule = CourseSchedule.objects.filter(course=course)
        return render(request, self.template_name, {'course': course, 'schedule': schedule, 'form': form})


class CourseDashboardView(DetailView):
    model = CursosTeacher
    template_name = 'course/course_dashboard.html'
    context_object_name = 'curso'


class DeleteScheduleView(LoginRequiredMixin, View):
    def delete(self, request, schedule_id, *args, **kwargs):
        try:
            schedule = CourseSchedule.objects.select_related('course__teacher__user').filter(id=schedule_id).first()
            
            if not schedule:
                return JsonResponse({'success': False, 'error': 'El horario no existe'}, status=404)

            if request.user != schedule.course.teacher.user:
                return JsonResponse({'success': False, 'error': 'No tienes permisos para eliminar este horario'}, status=403)

            schedule.delete()
            return JsonResponse({'success': True, 'message': 'Horario eliminado correctamente'})

        except Exception as e:
            return JsonResponse({'success': False, 'error': f'Error al eliminar el horario: {str(e)}'}, status=500)
