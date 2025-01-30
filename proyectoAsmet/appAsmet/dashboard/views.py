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


# Vista de Dashboard
@login_required
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def dashboard(request):
    """
    Renderiza la página del dashboard general.
    """
    if not request.user.is_staff and request.user.role != 'admin':
        raise PermissionDenied
    total_usuarios = CustomUser.objects.count()  # Total de usuarios registrados
    total_cursos = Curso.objects.count()  # Contamos los cursos desde el modelo Curso
    total_docentes_solicitudes = Teacher.objects.filter(is_approved=False).count()  # Docentes pendientes de aprobación

    context = {
        'total_usuarios': total_usuarios,
        'total_cursos': total_cursos,
        'total_docentes_solicitudes': total_docentes_solicitudes,
    }
    return render(request, 'dashboard/dashboard.html', context)

# Vista de Solicitudes de Docentes usando CBV
class DocenteSolicitudListView(ListView):
    model = Teacher
    template_name = 'dashboard/docentes_solicitudes.html'
    context_object_name = 'solicitudes_docentes'
    queryset = Teacher.objects.filter(is_approved=False)

    def get_queryset(self):
        if not self.request.user.is_staff and self.request.user.role != 'admin':
            raise PermissionDenied
        return super().get_queryset()

# Vista de Detalles y Aprobación de Docente usando CBV
class DocenteDetailView(DetailView):
    model = Teacher
    template_name = 'dashboard/aprobar_docente.html'
    context_object_name = 'docente'

    def get_queryset(self):
        if not self.request.user.is_staff and self.request.user.role != 'admin':
            raise PermissionDenied
        return super().get_queryset()

    def post(self, request, *args, **kwargs):
        docente = self.get_object()
        docente.is_approved = True
        docente.save()

        # Lógica para asignar un curso al docente aprobado
        curso_asignado = Curso.objects.first()  # Asigna el primer curso disponible
        docente.curso_asignado = curso_asignado
        docente.save()

        return redirect('dashboard:docentes_solicitudes')  # Redirige al listado de solicitudes de docentes

# Vista de Dashboard de Estudiantes
@login_required
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def student_dashboard(request):
    """
    Renderiza el dashboard específico para estudiantes.
    """
    if request.user.role != 'student':
        return render(request, 'errors/403.html', status=403)  # Página de error si no es estudiante
    # Lógica para mostrar los cursos disponibles desde el modelo
    available_courses = Curso.objects.all()
    context = {
        'available_courses': available_courses,
    }
    return render(request, 'dashboard/student_dashboard.html', context)


@login_required
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def teacher_registration_requests(request):
    """
    Muestra las solicitudes de preinscripción de los docentes pendientes de aprobación.
    Solo accesible por el administrador.
    """
    if not request.user.is_staff and request.user.role != 'admin':
        raise PermissionDenied

    # Obtener todos los profesores cuya solicitud aún está pendiente
    pending_requests = Teacher.objects.filter(estado='pendiente')  # Suponiendo que 'estado' es el campo de la solicitud

    context = {
        'pending_requests': pending_requests,
    }
    return render(request, 'dashboard/teacher_registration_requests.html', context)


@login_required
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def approve_teacher(request, teacher_id):
    if not request.user.is_staff and request.user.role != 'admin':
        raise PermissionDenied

    try:
        teacher = Teacher.objects.get(id=teacher_id)
        teacher.estado = 'aprobado'  # Cambiar estado a 'aprobado'
        teacher.save()

        messages.success(request, 'La solicitud de inscripción ha sido aprobada.')
        return HttpResponseRedirect(reverse('teacher_registration_requests'))
    except Teacher.DoesNotExist:
        messages.error(request, 'Profesor no encontrado.')
        return HttpResponseRedirect(reverse('teacher_registration_requests'))

@login_required
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def reject_teacher(request, teacher_id):
    if not request.user.is_staff and request.user.role != 'admin':
        raise PermissionDenied

    try:
        teacher = Teacher.objects.get(id=teacher_id)
        teacher.estado = 'rechazado'  # Cambiar estado a 'rechazado'
        teacher.save()

        messages.success(request, 'La solicitud de inscripción ha sido rechazada.')
        return HttpResponseRedirect(reverse('teacher_registration_requests'))
    except Teacher.DoesNotExist:
        messages.error(request, 'Profesor no encontrado.')
        return HttpResponseRedirect(reverse('teacher_registration_requests'))