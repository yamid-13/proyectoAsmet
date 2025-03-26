from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.views.generic import CreateView, TemplateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from .forms import TeacherPreRegistrationForm, CursosTeacherForm
from .models import CourseSchedule, TeacherPreRegistration, Teacher, CursosTeacher
from django.shortcuts import redirect
from django.views import View


class TeacherPreRegistrationView(CreateView):
    model = TeacherPreRegistration
    form_class = TeacherPreRegistrationForm
    template_name = 'teachers/pre_registrations.html'
    success_url = reverse_lazy('teachers:pre_registration_success')

    def form_valid(self, form):
        # Guardar la preinscripción con la imagen del curso si se proporciona
        form.instance.course_image = self.request.FILES.get('course_image')
        return super().form_valid(form)


class PreRegistrationSuccessView(TemplateView):
    """
    Vista para la página de éxito después de la preinscripción.
    """
    template_name = 'teachers/pre-registrations_success.html'


# Vista para la creación de cursos por parte de los docentes
class CreateCourseView(LoginRequiredMixin, CreateView):
    """
    Vista para que los docentes puedan crear un curso y enviarlo a revisión del administrador.
    """
    model = CursosTeacher
    form_class = CursosTeacherForm
    template_name = 'teachers/create_course.html'
    success_url = reverse_lazy('dashboard:teacher_dashboard')

    def form_valid(self, form):
        """
        Se ejecuta si el formulario es válido. Aquí validamos que el docente sea aprobado antes de enviar el curso.
        """
        teacher = Teacher.objects.filter(user=self.request.user, is_approved=True).first()
        if not teacher:
            messages.error(self.request, "No puedes crear un curso porque aún no eres un docente aprobado.")
            return redirect('dashboard:teacher_dashboard')

        # Asignamos el docente y el estado del curso.
        form.instance.teacher = teacher
        form.instance.is_approved = False  # El curso debe ser revisado por el admin
        messages.success(self.request, "Tu curso ha sido enviado para revisión.")
        return super().form_valid(form)

    def form_invalid(self, form):
        """
        Si el formulario es inválido (es decir, si alguna validación falla), mostramos los errores y no lo guardamos.
        """
        messages.error(self.request, "Por favor, corrige los errores del formulario.")
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        """
        Añadimos el número de estudiantes inscritos y si el curso puede comenzar o no.
        """
        context = super().get_context_data(**kwargs)

        if self.object:
            curso = self.object
            curso.update_can_start()
            context['can_start'] = curso.can_start
        else:
            context['can_start'] = False

        return context

           
class StartCourseView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        curso_id = self.kwargs.get('curso_id')
        curso = get_object_or_404(CursosTeacher, id=curso_id)

        # Verificar que el usuario sea el docente del curso
        if curso.teacher.user != request.user:
            messages.error(request, "No tienes permiso para iniciar este curso.")
            return redirect('dashboard:teacher_dashboard')

        # Verificar si el curso tiene al menos 10 estudiantes
        if curso.count_students() >= 10:
            curso.teacher_confirmed_start = True
            curso.status = 'aprobado'
            curso.save()
            messages.success(request, "El curso ha comenzado con éxito.")
        else:
            messages.error(request, "El curso aún no tiene suficientes estudiantes para comenzar.")

        return redirect('course:approved_courses_list')







