from asyncio import Event
from datetime import timezone
import logging
from time import localtime
from venv import logger
from django.db import IntegrityError
from django.forms import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, View
from django.contrib import messages
from appAsmet.teachers.models import Attendance, CourseMaterial, CourseSchedule, CursosTeacher, StudentCourseEnrollment
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.generic import View
from appAsmet.course.forms import CourseMaterialForm, CursoRechazoForm  # Asegúrate de crear este formulario
from django.http import Http404, HttpResponseForbidden, JsonResponse
from django.views.generic import DetailView
from django.db.models import Count
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from appAsmet.course.forms import CourseScheduleForm
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.views.generic import ListView
from django.db.models import Count
from django.core.exceptions import ObjectDoesNotExist
from django.utils import timezone
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator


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
    Vista para desinscribir a un estudiante de un curso en el rol de docente en el dashboard.
    """

    def post(self, request, enrollment_id):
        # Obtén la inscripción usando el ID
        enrollment = get_object_or_404(StudentCourseEnrollment, id=enrollment_id)
        curso = enrollment.course

        # Verifica que el curso pertenece al docente logueado
        if curso.teacher.user != request.user:
            raise Http404("No autorizado para realizar esta acción")

        # Eliminar la inscripción
        enrollment.delete()

        # Verificar si el curso ahora tiene menos de 10 estudiantes
        if curso.count_students() < 10:
            curso.teacher_confirmed_start = False  # Desactivar curso si baja de 10 estudiantes
            curso.save()

        # Mensaje de éxito después de la desinscripción
        messages.success(request, f"{enrollment.student.username} {enrollment.student.get_full_name()} se ha desinscrito del curso {curso.name} exitosamente.")

        # Redirigir al detalle del curso
        return redirect('course:view_course_details', pk=curso.pk)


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

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        enrollment = self.get_object()

        # Agregar asistencias y ausencias al contexto
        context['attendance_count'] = enrollment.count_attendances()
        context['absence_count'] = enrollment.count_absences()

        # Obtener los materiales de estudio del curso
        context['materials'] = CourseMaterial.objects.filter(course=enrollment.course, is_active=True)

        return context


      
class CourseScheduleView(PermissionRequiredMixin, View):
    """
    Vista para gestionar el horario del curso y actualizar las fechas de inicio y fin.
    Solo los docentes con el permiso adecuado pueden acceder.
    """
    template_name = 'course/course_schedule.html'
    permission_required = 'appAsmet.can_manage_schedule'
    raise_exception = True  # Devuelve 403 si el usuario no tiene permiso

    def get(self, request, curso_id):
        course = get_object_or_404(CursosTeacher, id=curso_id, teacher__user=request.user)
        schedule = CourseSchedule.objects.filter(course=course)
        form = CourseScheduleForm()
        return render(request, self.template_name, {
            'course': course,
            'schedule': schedule,
            'form': form
        })

    def post(self, request, curso_id):
        course = get_object_or_404(CursosTeacher, id=curso_id, teacher__user=request.user)
        form = CourseScheduleForm(request.POST)  # Asegúrate de inicializar el formulario

        try:
            if 'update_dates' in request.POST:
                start_date = request.POST.get('start_date')
                end_date = request.POST.get('end_date')

                if start_date and end_date:
                    if start_date > end_date:
                        messages.error(request, "La fecha de inicio no puede ser mayor que la fecha de fin.")
                    else:
                        course.start_date = start_date
                        course.end_date = end_date
                        course.save()
                        messages.success(request, "Fechas de inicio y fin actualizadas correctamente.")
                        return redirect('course:course_schedule', curso_id=course.id)
                else:
                    messages.error(request, "Debe ingresar ambas fechas.")

            elif form.is_valid():
                # Aquí ya es seguro acceder al formulario y guardar el horario
                schedule = form.save(commit=False)
                schedule.course = course
                schedule.save()
                messages.success(request, "Horario agregado correctamente.")
                return redirect('course:course_schedule', curso_id=course.id)

        except IntegrityError:
            messages.error(request, "Error al guardar los cambios. Por favor, intente nuevamente.")
        except ValidationError as e:
            messages.error(request, f"Error de validación: {e.message}")
        except Exception as e:
            messages.error(request, f"Ocurrió un error inesperado: {str(e)}")

        # Si llegamos aquí, significa que el formulario no es válido o no se pasó 'update_dates'
        schedule = CourseSchedule.objects.filter(course=course)
        return render(request, self.template_name, {
            'course': course,
            'schedule': schedule,
            'form': form  # Asegúrate de pasar el formulario para mostrar los errores
        })
        
            
class CourseDashboardView(DetailView):
    model = CursosTeacher
    template_name = 'course/course_dashboard.html'
    context_object_name = 'curso'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        curso = self.get_object()
        
        # Obtener los estudiantes inscritos
        estudiantes_inscritos = StudentCourseEnrollment.objects.filter(course=curso)

        # Obtener los materiales del curso
        materiales = CourseMaterial.objects.filter(course=curso)

        # Agregar al contexto
        context['estudiantes_inscritos'] = estudiantes_inscritos
        context['materiales'] = materiales

        return context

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


class CourseMaterialView(LoginRequiredMixin, UserPassesTestMixin, View):
    """
    Vista para la gestión de materiales de estudio de un curso.
    Solo permite a los docentes dueños del curso gestionar los materiales.
    """
    template_name = "course/course_material.html"

    def test_func(self):
        """Verifica si el usuario es un docente y tiene acceso al curso."""
        course_id = self.kwargs.get('course_id')
        course = CursosTeacher.objects.filter(id=course_id, teacher__user=self.request.user).exists()
        return course

    def handle_no_permission(self):
        """Maneja el caso en que un usuario no tenga permisos."""
        messages.error(self.request, "No tienes permiso para gestionar este curso.")
        return redirect('dashboard:teacher_dashboard')

    def get(self, request, course_id):
        """Muestra la lista de materiales de un curso y el formulario para agregar nuevos."""
        course = get_object_or_404(CursosTeacher, id=course_id, teacher__user=request.user)
        materials = CourseMaterial.objects.filter(course=course, is_active=True)
        form = CourseMaterialForm()

        return render(request, self.template_name, {
            'course': course,
            'materials': materials,
            'form': form
        })

    def post(self, request, course_id):
        """Procesa el formulario para agregar un nuevo material de estudio."""
        course = get_object_or_404(CursosTeacher, id=course_id, teacher__user=request.user)
        form = CourseMaterialForm(request.POST, request.FILES)
        
        if form.is_valid():
            try:
                material = form.save(commit=False)
                material.course = course
                material.created_by = request.user
                material.is_active = True  # Se guarda como activo por defecto
                material.save()
                messages.success(request, "Material de estudio agregado exitosamente.")
                return redirect('course:course_material', course_id=course.id)
            except Exception as e:
                messages.error(request, f"Ocurrió un error inesperado: {str(e)}")
        else:
            messages.error(request, "Hubo un error en el formulario. Revisa los campos.")

        materials = CourseMaterial.objects.filter(course=course, is_active=True)
        return render(request, self.template_name, {
            'course': course,
            'materials': materials,
            'form': form
        })


class DeleteCourseMaterialView(LoginRequiredMixin, UserPassesTestMixin, View):
    """
    Vista para eliminar un material de estudio. Solo el docente que lo creó puede eliminarlo.
    """
    def test_func(self):
        """Verifica que el usuario sea el creador del material."""
        material = get_object_or_404(CourseMaterial, id=self.kwargs['pk'])
        return self.request.user == material.created_by
    
    def handle_no_permission(self):
        """Maneja la falta de permisos mostrando un mensaje de error."""
        messages.error(self.request, "No tienes permiso para eliminar este material.")
        return redirect('course:course_material', course_id=self.kwargs['course_id'])

    def post(self, request, *args, **kwargs):
        """Maneja la eliminación del material marcándolo como eliminado."""
        try:
            material = get_object_or_404(CourseMaterial, id=self.kwargs['pk'])
            material.is_active = False  
            material.deleted_at = timezone.now()  
            material.deleted_by = request.user
            material.save()
            messages.success(request, "Material eliminado correctamente.")
            return redirect('course:course_material', course_id=material.course.id)
        except CourseMaterial.DoesNotExist:
            messages.error(request, "El material no existe.")
        except Exception as e:
            messages.error(request, f"Error al eliminar el material: {str(e)}")
        
        return redirect('course:course_material', course_id=self.kwargs['course_id'])


class UpdateCourseMaterialView(LoginRequiredMixin, UserPassesTestMixin, View):
    """
    Vista para editar un material de estudio.
    Solo el docente que creó el material puede modificarlo.
    """

    def test_func(self):
        """Verifica que el usuario sea el creador del material."""
        material = get_object_or_404(CourseMaterial, id=self.kwargs['pk'])
        return self.request.user == material.created_by

    def handle_no_permission(self):
        """Maneja la falta de permisos mostrando un mensaje de error."""
        messages.error(self.request, "No tienes permiso para editar este material.")
        return redirect('course:course_material', course_id=self.kwargs['course_id'])

    def get(self, request, *args, **kwargs):
        """Muestra el formulario de edición con los datos actuales del material."""
        material = get_object_or_404(CourseMaterial, id=self.kwargs['pk'])
        form = CourseMaterialForm(instance=material)
        return render(request, 'course/edit_material.html', {'form': form, 'material': material})

    def post(self, request, *args, **kwargs):
        """Procesa la edición del material de estudio."""
        try:
            material = get_object_or_404(CourseMaterial, id=self.kwargs['pk'])
            form = CourseMaterialForm(request.POST, request.FILES, instance=material)

            if form.is_valid():
                updated_material = form.save(commit=False)
                updated_material.updated_at = timezone.now()
                updated_material.updated_by = request.user
                updated_material.save()
                messages.success(request, "Material actualizado correctamente.")
                return redirect('course:course_material', course_id=self.kwargs['course_id'])
            else:
                messages.error(request, "Por favor corrige los errores en el formulario.")
        
        except Exception as e:
            messages.error(request, f"Error al actualizar el material: {str(e)}")
        
        return render(request, 'course/edit_material.html', {'form': form, 'material': material})   


class RegisterMaterialView(LoginRequiredMixin, UserPassesTestMixin, View):
    """
    Vista para registrar cuando un estudiante accede a un material de estudio.

    - Verifica que el usuario tenga acceso al curso.
    - Registra la fecha y usuario que visualizó el material.
    - Maneja errores y responde en formato JSON.
    """

    def test_func(self):
        """
        Verifica que el usuario sea un estudiante inscrito en el curso del material.
        """
        material_id = self.kwargs.get("material_id")
        material = get_object_or_404(CourseMaterial, id=material_id)

        # Verificar si el usuario está inscrito en el curso
        return material.course.students.filter(user=self.request.user).exists()

    def handle_no_permission(self):
        """
        Maneja el caso en que un usuario no tenga permisos para acceder al material.
        """
        return JsonResponse({"error": "No tienes permiso para ver este material."}, status=403)

    def post(self, request, material_id):
        """
        Registra la vista del material por parte del usuario actual.
        """
        try:
            material = get_object_or_404(CourseMaterial, id=material_id)

            # Actualizar los campos de última vista
            material.last_viewed_at = timezone.now()
            material.last_viewed_by = request.user
            material.views += 1  # Incrementar contador de vistas
            material.save()

            return JsonResponse({"message": "Vista registrada con éxito."})

        except CourseMaterial.DoesNotExist:
            return JsonResponse({"error": "El material no existe."}, status=404)

        except Exception as e:
            return JsonResponse({"error": f"Ocurrió un error: {str(e)}"}, status=500)    


class MaterialStatisticsView(LoginRequiredMixin, UserPassesTestMixin, View):
    """
    Vista para obtener las estadísticas de visualización de un material de estudio.
    - Verifica que el usuario tenga acceso al curso del material.
    - Devuelve el número de vistas, último usuario que lo vio y la última fecha de visualización.
    """
    
    def test_func(self):
        """
        Se verifica que el usuario sea un docente del curso o un estudiante inscrito.
        """
        material_id = self.kwargs.get("material_id")
        material = get_object_or_404(CourseMaterial, id=material_id)
        user = self.request.user
        
        return user == material.course.teacher.user or material.course.students.filter(user=user).exists()

    def handle_no_permission(self):
        """
        Maneja el caso en que un usuario no tenga permisos para ver las estadísticas.
        """
        return JsonResponse({"error": "No tienes permiso para ver las estadísticas de este material."}, status=403)
    
    def get(self, request, material_id):
        """
        Retorna las estadísticas del material en formato JSON.
        """
        try:
            material = get_object_or_404(CourseMaterial, id=material_id)
            
            data = {
                "views": material.views,
                "last_viewed_by": material.last_viewed_by.get_full_name() if material.last_viewed_by else "N/A",
                "last_viewed_at": localtime(material.last_viewed_at).strftime('%Y-%m-%d %H:%M:%S') if material.last_viewed_at else "N/A"
            }
            return JsonResponse(data)
        
        except CourseMaterial.DoesNotExist:
            return JsonResponse({"error": "El material no existe."}, status=404)
        
        except Exception as e:
            return JsonResponse({"error": f"Ocurrió un error: {str(e)}"}, status=500)     
        

class ManageStudentsView(LoginRequiredMixin, View): 
    """
    Vista para que los docentes administren a los estudiantes inscritos en su curso.
    """
    template_name = "course/manage_students.html"

    def get(self, request, course_id):
        """
        Muestra la lista de estudiantes inscritos en el curso con paginación.
        """
        try:
            curso = get_object_or_404(CursosTeacher, id=course_id)

            # Verificamos que el usuario es el docente del curso
            if curso.teacher.user != request.user:
                messages.error(request, "No tienes permiso para administrar este curso.")
                return redirect("dashboard:teacher_dashboard")  

            # ✅ Se eliminó el filtro por 'status'
            estudiantes_inscritos = StudentCourseEnrollment.objects.filter(course=curso)

            # Implementación de paginación
            paginator = Paginator(estudiantes_inscritos, 5) 
            page_number = request.GET.get("page")
            estudiantes_paginados = paginator.get_page(page_number)

            context = {
                "curso": curso,
                "estudiantes_inscritos": estudiantes_paginados,
            }
            return render(request, self.template_name, context)

        except Exception as e:
            messages.error(request, f"Error al obtener la lista de estudiantes: {str(e)}")
            return redirect("dashboard:teacher_dashboard")

    def post(self, request, course_id):
        """
        Maneja las acciones de actualización de estado o desinscripción de estudiantes.
        """
        try:
            curso = get_object_or_404(CursosTeacher, id=course_id)

            # Verificamos que el usuario es el docente del curso
            if curso.teacher.user != request.user:
                messages.error(request, "No tienes permiso para administrar este curso.")
                return redirect("dashboard:teacher_dashboard")

            student_id = request.POST.get("student_id")
            new_status = request.POST.get("status")
            comment = request.POST.get("comment", "")
            action = request.POST.get("action")

            estudiante = get_object_or_404(StudentCourseEnrollment, id=student_id, course=curso)

            if action == "update_status":
                # 🔴 Este bloque necesita que tengas un campo 'status' en el modelo
                messages.warning(request, "La funcionalidad de cambiar estado requiere el campo 'status' en el modelo.")
                # Puedes comentar o eliminar esta parte si no usarás 'status'
                # estudiante.status = new_status
                # estudiante.save()
                # messages.success(request, "Estado del estudiante actualizado correctamente.")

            elif action == "remove_student":
                estudiante.delete()
                messages.success(request, "Estudiante desinscrito correctamente.")
                # Aquí se podría agregar la lógica para enviar una notificación al estudiante

            return redirect("manage_students", course_id=course_id)

        except Exception as e:
            messages.error(request, f"Error al procesar la solicitud: {str(e)}")
            return redirect("manage_students", course_id=course_id)
