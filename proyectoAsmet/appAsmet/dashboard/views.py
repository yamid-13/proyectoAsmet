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
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
import random
import string
import logging
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView
from appAsmet.teachers.models import CursosTeacher, StudentCourseEnrollment
from appAsmet.teachers.forms import CursosTeacherForm
from django.views.generic import DetailView
from django.urls import reverse


# Configurar logging para depurar errores
logger = logging.getLogger(__name__)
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
        total_cursos = CursosTeacher.objects.count() # Contamos los cursos desde el modelo Curso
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
        # Asegúrate de que el usuario sea un estudiante
        if self.request.user.role != 'student':
            return render(self.request, 'errors/403.html', status=403)  # Página de error si no es estudiante
        
        # Filtrar solo los cursos aprobados
        return CursosTeacher.objects.filter(status='aprobado')


# Vista basada en clase para el Dashboard de Teachers
class TeachersDashboardView(LoginRequiredMixin, ListView):
    model = CursosTeacher
    template_name = 'dashboard/teacher_dashboard.html'
    context_object_name = 'courses'
    paginate_by = 7  
    

    def dispatch(self, request, *args, **kwargs):
        """Verificación si el usuario es un docente"""
        if request.user.role != 'teacher':
            return render(request, 'errors/403.html', status=403)
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        queryset = CursosTeacher.objects.filter(teacher__user=self.request.user)

        # Filtrado por búsqueda de nombre de curso
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(name__icontains=search_query)

        # Filtrado por estado
        status_filter = self.request.GET.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        # Ordenamiento (por ejemplo, por nombre o estado)
        order_by = self.request.GET.get('order_by', 'name')  # Por defecto se ordena por nombre
        if order_by in ['name', 'status', 'created_at']:  # Campos válidos para ordenar
            queryset = queryset.order_by(order_by)  # Aquí ordenamos la consulta

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Contadores de cursos
        context['total_courses'] = CursosTeacher.objects.filter(teacher__user=self.request.user).count()
        context['approved_courses'] = CursosTeacher.objects.filter(teacher__user=self.request.user, status='aprobado').count()
        context['rejected_courses'] = CursosTeacher.objects.filter(teacher__user=self.request.user, status='rechazado').count()
        context['pending_courses'] = CursosTeacher.objects.filter(teacher__user=self.request.user, status='pendiente').count()

        # Contar estudiantes inscritos en cursos del docente
        enrolled_students = StudentCourseEnrollment.objects.filter(
            course__teacher__user=self.request.user
        ).values('student').distinct()  # Obtenemos los estudiantes únicos
        context['total_students'] = len(enrolled_students)

        # Promedio de estudiantes por curso
        context['avg_students'] = context['total_students'] / len(context['courses']) if context['courses'] else 0

        # Cursos rechazados con comentarios
        rejected_courses_with_comments = CursosTeacher.objects.filter(
            teacher__user=self.request.user, status='rechazado'
        ).values('name', 'reject_reason')  
        context['rejected_courses_with_comments'] = rejected_courses_with_comments

        return context


class CreateCourseView(LoginRequiredMixin, CreateView):
    """
    Vista para que los docentes creen nuevos cursos. rol (teacher)
    """
    model = CursosTeacher
    form_class = CursosTeacherForm
    template_name = 'dashboard/teacher_create_course.html'
    success_url = reverse_lazy('dashboard:teacher_dashboard')  # Redirigir al dashboard después de crear el curso
    
    def form_valid(self, form):
        """
        Asigna automáticamente el docente autenticado al curso antes de guardarlo.
        """
        teacher = self.request.user.teacher  
        form.instance.teacher = teacher
        return super().form_valid(form)    


# Vista basada en clase para las Solicitudes de Docentes
class DocenteSolicitudListView(ListView):
    """
    Vista para listar las solicitudes de docentes pendientes de aprobación.(admin)
    """
    model = TeacherPreRegistration
    template_name = 'dashboard/docentes_solicitudes.html'
    context_object_name = 'solicitudes_docentes'
    queryset = TeacherPreRegistration.objects.filter(is_approved=False).order_by('created_at')  # Ordenamos por fecha

    def get_queryset(self):
        if not self.request.user.is_staff and self.request.user.role != 'admin':
            raise PermissionDenied
        return super().get_queryset()


# Vista basada en clase para los detalles y la aprobación de un docente
class DocenteDetailView(DetailView):
    """
    Vista para ver los detalles de un docente y aprobarlo.(admiin)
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


class ApproveTeacherView(DetailView):
    """
    Vista para aprobar la preinscripción de un docente.(admin)
    """
    model = TeacherPreRegistration
    template_name = 'dashboard/approve_teacher.html'
    context_object_name = 'teacher_pre_registration'

    def post(self, request, *args, **kwargs):
        """Se maneja la lógica de aprobación del docente sin aprobar su curso automáticamente."""

        teacher_pre_registration = self.get_object()
        #print(f"Iniciando aprobación del docente: {teacher_pre_registration.first_name} {teacher_pre_registration.last_name}")

        if teacher_pre_registration.is_approved:
            messages.error(request, 'Este docente ya ha sido aprobado.')
            return HttpResponseRedirect(reverse('dashboard:docentes_solicitudes'))

        if not teacher_pre_registration.email:
            messages.error(request, 'No se puede aprobar un docente sin un correo válido.')
            return HttpResponseRedirect(reverse('dashboard:docentes_solicitudes'))

        # Crear usuario
        password, user = self.create_or_update_user(teacher_pre_registration)

        # Enviar credenciales por correo
        if user:
            self.send_approval_email(teacher_pre_registration, user, password)

        # Crear el objeto Teacher
        try:
            teacher = self.create_teacher(teacher_pre_registration, user)

            # Marcar la solicitud como aprobada
            teacher_pre_registration.is_approved = True
            teacher_pre_registration.save()
            # print("Solicitud de preinscripción marcada como aprobada.")

            messages.success(request, f'El docente {teacher_pre_registration.first_name} ha sido aprobado y se le ha enviado un correo con sus credenciales.')
            return redirect('dashboard:historial_solicitudes')

        except Exception as e:
            logger.error(f"Error al aprobar al docente: {e}")
            # print(f"Error al aprobar al docente: {e}")
            messages.error(request, 'Ocurrió un error al aprobar al docente.')
            return HttpResponseRedirect(reverse('dashboard:docentes_solicitudes'))

    def create_or_update_user(self, teacher_pre_registration):
        """Crea o actualiza un usuario para el docente."""
        # Generar una contraseña aleatoria en texto plano
        password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
        # print(f"Contraseña generada: {password}")

        if not teacher_pre_registration.user:
          # print("No se encontró un usuario asociado, creando uno nuevo...")
            User = get_user_model()

            # Crear el usuario con la contraseña en texto plano (Django encriptará la contraseña automáticamente)
            user = User.objects.create_user(
                username=teacher_pre_registration.email,
                email=teacher_pre_registration.email,
                password=password,  # Se guardará encriptada
                role='teacher'
            )
            # print(f"Usuario creado: {user.email}")
            teacher_pre_registration.user = user
            teacher_pre_registration.save()
        else:
            # print("El usuario ya existía, se usará el existente.")
            # Si el usuario ya existe, asignamos la contraseña en texto claro y luego la encriptamos
            teacher_pre_registration.user.set_password(password)
            teacher_pre_registration.user.save()
            user = teacher_pre_registration.user

        return password, user  # Regresamos la contraseña en texto claro para enviarla en el correo

    def send_approval_email(self, teacher_pre_registration, user, password):
        """Envía el correo con las credenciales al docente."""
      # print("Preparando para enviar el correo...")

        # Aquí se usa la contraseña en texto plano (sin encriptar)
        result = send_mail(
            subject="Tu cuenta ha sido aprobada",
            message=f"Hola {teacher_pre_registration.first_name},\n\n"
                    f"Tu solicitud ha sido aprobada. Tus credenciales son:\n\n"
                    f"Usuario: {teacher_pre_registration.email}\n"
                    f"Contraseña: {password}\n\n"  # Usamos la contraseña en texto claro
                    f"Saludos,\nEquipo de Administración",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[teacher_pre_registration.email],
            fail_silently=False,
        )
        # print(f"Resultado del envío de correo: {result} (1 o más indica éxito)")

    def create_teacher(self, teacher_pre_registration, user):
        """Crea el objeto Teacher sin asociar un curso todavía."""
        # print("Creando objeto Teacher...")
        teacher = Teacher.objects.create(
            user=user,
            full_name=f"{teacher_pre_registration.first_name} {teacher_pre_registration.last_name}",
            title='Profesor',
            specialization=teacher_pre_registration.specialty,
            is_approved=True
        )
        # print(f"Docente creado: {teacher.full_name}")
        return teacher



class ApproveCoursesView(ListView):
    """Vista para listar y aprobar/rechazar cursos pendientes. (admin)"""

    model = CursosTeacher
    template_name = "dashboard/approve_courses.html"
    context_object_name = "cursos_pendientes"

    def get_queryset(self):
        """Filtra los cursos que aún no han sido aprobados."""
        return CursosTeacher.objects.filter(is_approved=False)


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


class RejectTeacherView(DetailView):
    """Vista para rechazar la preinscripción de un docente."""

    model = TeacherPreRegistration
    template_name = 'dashboard/reject_teacher.html'
    context_object_name = 'teacher_pre_registration'

    def post(self, request, *args, **kwargs):
        """Lógica para rechazar al docente al recibir una solicitud POST."""

        teacher_pre_registration = self.get_object()

        # Verificar si el docente ya ha sido rechazado
        if teacher_pre_registration.is_approved is False:
            messages.error(request, 'Este docente ya ha sido rechazado.')
            return redirect('dashboard:docentes_solicitudes')

        try:
            # Marcar la solicitud como rechazada
            teacher_pre_registration.is_approved = False
            teacher_pre_registration.save()
            messages.success(request, f'El docente {teacher_pre_registration.first_name} {teacher_pre_registration.last_name} ha sido rechazado.')

        except Exception as e:
            messages.error(request, 'Ocurrió un error al rechazar al docente.')
            print(f"Error al rechazar al docente: {e}")
        
        return redirect('dashboard:docentes_solicitudes')
