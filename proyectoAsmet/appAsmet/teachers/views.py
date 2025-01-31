from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.generic import CreateView, TemplateView
from .forms import TeacherPreRegistrationForm  # Importa el formulario aquí
from django.urls import reverse_lazy
from appAsmet.teachers.models import TeacherPreRegistration

class TeacherPreRegistrationView(CreateView):
    """
    Vista para el formulario de preinscripción de docentes.
    """
    model = TeacherPreRegistration
    form_class = TeacherPreRegistrationForm
    template_name = 'teachers/pre_registrations.html'
    success_url = reverse_lazy('teachers:pre_registration_success')

    def form_valid(self, form):
        """
        Método que se ejecuta cuando el formulario es válido.
        """
        messages.success(self.request, '¡Tu preinscripción fue exitosa! El administrador revisará tu solicitud.')
        return super().form_valid(form)

    def form_invalid(self, form):
        """
        Método que se ejecuta cuando el formulario es inválido.
        """
        # Imprimir errores del formulario en la consola para depuración
        print("Errores del formulario:", form.errors)
        messages.error(self.request, 'Hubo un error con tu preinscripción. Por favor, revisa los campos.')
        return super().form_invalid(form)


class PreRegistrationSuccessView(TemplateView):
    """
    Vista para la página de éxito después de la preinscripción.
    """
    template_name = 'teachers/pre-registrations_success.html'