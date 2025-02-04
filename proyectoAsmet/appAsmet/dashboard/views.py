from django.shortcuts import render, redirect
from django.views.generic import ListView, DetailView
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import cache_control
from django.core.exceptions import PermissionDenied
from appAsmet.models import Curso, CustomUser
from django.urls import reverse_lazy
from django.http import HttpResponseForbidden
from appAsmet.teachers.models import Teacher
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib import messages
from appAsmet.teachers.models import TeacherPreRegistration, Teacher, CursosTeacher
from django.contrib.auth import get_user_model
from django.views.generic import ListView
from django.db.models import Q
from django.utils.dateparse import parse_date
from django.core.paginator import Paginator

decorators = [login_required, cache_control(no_cache=True, must_revalidate=True, no_store=True)]

# Vista basada en clase para el Dashboard
class DashboardView(ListView):
    """
    Vista para el Dashboard general.
    """
    model = CustomUser
    template_name = 'dashboard/dashboard.html'
    context_object_name = 'total_usuarios'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if not self.request.user.is_staff and self.request.user.role != 'admin':
            raise PermissionDenied
        total_usuarios = CustomUser.objects.count()
        total_cursos = CustomUser.objects.count() # Contamos los cursos desde el modelo Curso
        total_docentes_solicitudes = TeacherPreRegistration.objects.filter(is_approved=False).count() # Docentes pendientes de aprobación
        context['total_usuarios'] = total_usuarios
        context['total_cursos'] = total_cursos
        context['total_docentes_solicitudes'] = total_docentes_solicitudes
        return context


# Vista basada en clase para el Dashboard de Estudiantes
class StudentDashboardView(ListView):
    """
    Vista para el Dashboard específico para estudiantes.
    """
    model = CursosTeacher
    template_name = 'dashboard/student_dashboard.html'
    context_object_name = 'available_courses'


    def get_queryset(self):
        if self.request.user.role != 'student':
            return render(self.request, 'errors/403.html', status=403) # Página de error si no es estudiante
        return CursosTeacher.objects.all()


# Vista basada en clase para las Solicitudes de Docentes
class DocenteSolicitudListView(ListView):
    """
    Vista para listar las solicitudes de docentes pendientes de aprobación.
    """
    model = TeacherPreRegistration
    template_name = 'dashboard/docentes_solicitudes.html'
    context_object_name = 'solicitudes_docentes'
    queryset = TeacherPreRegistration.objects.filter(is_approved=False)

    def get_queryset(self):
        if not self.request.user.is_staff and self.request.user.role != 'admin':
            raise PermissionDenied
        return super().get_queryset()
        

# Vista basada en clase para los detalles y la aprobación de un docente
class DocenteDetailView(DetailView):
    """
    Vista para ver los detalles de un docente y aprobarlo.
    """
    model = Teacher
    template_name = 'dashboard/aprobar_docente.html'
    context_object_name = 'docente'

    def get_queryset(self):
        if not self.request.user.is_staff and self.request.user.role != 'admin':
            raise PermissionDenied
        return super().get_queryset()

    def post(self, request, *args, **kwargs):
        docente = self.get_object()
        # Verificar si ya está aprobado
        if docente.is_approved:
            messages.error(request, 'Este docente ya ha sido aprobado.')
            return redirect('dashboard:docentes_solicitudes')
        docente.is_approved = True
        docente.save()
        # Lógica para asignar un curso al docente aprobado
        curso_asignado = Curso.objects.first() # Asigna el primer curso disponible
        docente.curso_asignado = curso_asignado
        docente.save()
        messages.success(request, 'El docente ha sido aprobado exitosamente.')
        return redirect('dashboard:docentes_solicitudes')
    

# Vista basada en clase para las solicitudes de registro de docentes pendientes
class TeacherRegistrationRequestsView(ListView):
    """
    Vista para ver las solicitudes de registro de docentes pendientes (solo para admin).
    """
    model = Teacher
    template_name = 'dashboard/teacher_registration_requests.html'
    context_object_name = 'pending_requests'

    def get_queryset(self):
        if not self.request.user.is_staff and self.request.user.role != 'admin':
            raise PermissionDenied
        return Teacher.objects.filter(is_approved=False)


# Vista para aprobar un docente
class ApproveTeacherView(DetailView):
    model = TeacherPreRegistration
    template_name = 'dashboard/approve_teacher.html'
    context_object_name = 'teacher_pre_registration'

    def post(self, request, *args, **kwargs):
        teacher_pre_registration = self.get_object()

        if teacher_pre_registration.is_approved:
            messages.error(request, 'Este docente ya ha sido aprobado.')
            return HttpResponseRedirect(reverse('dashboard:docentes_solicitudes'))

        # Si no hay un usuario asignado, crear uno automáticamente
        if not teacher_pre_registration.user:
            User = get_user_model()
            user = User.objects.create_user(
                username=teacher_pre_registration.email,  # Usar el email como nombre de usuario
                email=teacher_pre_registration.email,
                password='password_temporal',  # Puedes generar una contraseña temporal
                role='teacher'  # Asignar el rol de docente
            )
            teacher_pre_registration.user = user
            teacher_pre_registration.save()

        # Crear el docente aprobado
        teacher = Teacher.objects.create(
            user=teacher_pre_registration.user,
            full_name=f"{teacher_pre_registration.first_name} {teacher_pre_registration.last_name}",
            title='Profesor',
            specialization=teacher_pre_registration.specialty,
            course_name=teacher_pre_registration.course_name,
            course_description=teacher_pre_registration.course_description,
            is_approved=True,
            course_image=teacher_pre_registration.course_image
        )

        # Crear el curso basado en la solicitud del docente
        curso_asignado = CursosTeacher.objects.create(
            name=teacher_pre_registration.course_name,
            description=teacher_pre_registration.course_description,
            teacher=teacher,
            students_required=teacher_pre_registration.students_needed,
            schedule=teacher_pre_registration.schedule,
            course_image=teacher_pre_registration.course_image
        )

        teacher_pre_registration.is_approved = True
        teacher_pre_registration.save()

        messages.success(request, 'El docente ha sido aprobado y su curso ya está disponible para los estudiantes.')
        return HttpResponseRedirect(reverse('dashboard:docentes_solicitudes'))


# Vista para rechazar un docente
class RejectTeacherView(DetailView):
    model = TeacherPreRegistration
    template_name = 'dashboard/reject_teacher.html'
    context_object_name = 'teacher_pre_registration'

    def post(self, request, *args, **kwargs):
        teacher_pre_registration = self.get_object()

        if teacher_pre_registration.is_approved:
            messages.error(request, 'Este docente ya ha sido aprobado.')
            return HttpResponseRedirect(reverse('dashboard:docentes_solicitudes'))

        teacher_pre_registration.is_approved = False
        teacher_pre_registration.save()

        messages.success(request, 'La solicitud de inscripción ha sido rechazada.')
        return HttpResponseRedirect(reverse('dashboard:docentes_solicitudes'))



class HistorialSolicitudesView(ListView):
    """
    Vista para ver el historial de solicitudes aprobadas y rechazadas de los docentes  (solo para admin).
    """
    model = TeacherPreRegistration
    template_name = 'dashboard/historial_solicitudes.html'
    context_object_name = 'solicitudes'
    

    def get_queryset(self):
        queryset = TeacherPreRegistration.objects.all()

        # Filtros existentes
        estado = self.request.GET.get('estado')
        nombre = self.request.GET.get('nombre')
        especialidad = self.request.GET.get('especialidad')

        if estado == 'aprobado':
            queryset = queryset.filter(is_approved=True)
        elif estado == 'rechazado':
            queryset = queryset.filter(is_approved=False)

        if nombre:
            queryset = queryset.filter(first_name__icontains=nombre) | queryset.filter(last_name__icontains=nombre)

        if especialidad:
            queryset = queryset.filter(specialty__icontains=especialidad)

        email = self.request.GET.get('email')
        fecha_inicio = self.request.GET.get('fecha_inicio')
        fecha_fin = self.request.GET.get('fecha_fin')
        ordenar_por = self.request.GET.get('ordenar_por')

        if email:
            queryset = queryset.filter(email__icontains=email)

        if fecha_inicio:
            fecha_inicio = parse_date(fecha_inicio)
            if fecha_inicio:
                queryset = queryset.filter(created_at__date__gte=fecha_inicio)

        if fecha_fin:
            fecha_fin = parse_date(fecha_fin)
            if fecha_fin:
                queryset = queryset.filter(created_at__date__lte=fecha_fin)

        # Ordenar por fecha
        if ordenar_por == 'reciente':
            queryset = queryset.order_by('-created_at')
        elif ordenar_por == 'antiguo':
            queryset = queryset.order_by('created_at')

        return queryset
    

