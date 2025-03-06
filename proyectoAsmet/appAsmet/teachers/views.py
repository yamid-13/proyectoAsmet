from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.generic import CreateView, TemplateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from .forms import TeacherPreRegistrationForm, CursosTeacherForm
from .models import TeacherPreRegistration, Teacher, CursosTeacher
from django.shortcuts import redirect
from django.views import View



class TeacherPreRegistrationView(CreateView):
    """
    Vista para el formulario de preinscripción de docentes.
    """
    model = TeacherPreRegistration
    form_class = TeacherPreRegistrationForm
    template_name = 'teachers/pre_registrations.html'
    success_url = reverse_lazy('teachers:pre_registration_success')

    def form_valid(self, form):
        email = form.cleaned_data.get('email')

        # Verificar si ya existe un docente aprobado con este email
        if Teacher.objects.filter(user__email=email, is_approved=True).exists():
            messages.error(self.request, 'Este usuario ya ha sido aprobado y registrado. No puedes volver a preinscribirte.')
            return redirect('teachers:teacher_pre_registration')

        # Guardar la preinscripción si no hay conflicto
        form.instance.course_image = self.request.FILES.get('course_image')

        return super().form_valid(form)

    def form_invalid(self, form):
        """
        Método que se ejecuta cuando el formulario es inválido.
        """
        print("Errores del formulario:", form.errors)
        return super().form_invalid(form)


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

     
     
     
     
     
class StartCourseView(View):
    """
    Vista para que el docente inicie el curso una vez que tenga los 10 estudiantes necesarios.
    """
    def post(self, request, *args, **kwargs):
        curso_id = self.kwargs.get('curso_id')
        curso = CursosTeacher.objects.get(id=curso_id)

        # Verificamos si el curso tiene al menos 10 estudiantes
        if curso.count_students() >= 10:
            curso.status = 'aprobado'  # o el estado que corresponda
            curso.save()
            messages.success(request, "El curso ha comenzado.")
        else:
            messages.error(request, "El curso aún no tiene suficientes estudiantes para comenzar.")

        return redirect('dashboard:teacher_dashboard')
    