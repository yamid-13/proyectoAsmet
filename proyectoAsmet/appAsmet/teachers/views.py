from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import TeacherPreRegistrationForm

def teacher_pre_registration(request):
    """
    Vista para el formulario de preinscripción de docentes.
    """
    if request.method == 'POST':
        form = TeacherPreRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            # Guardar los datos del formulario
            form.save()
            messages.success(request, '¡Tu preinscripción fue exitosa! El administrador revisará tu solicitud.')
            return redirect('teachers:pre_registration_success')  # Redirige a una página de éxito
        else:
            messages.error(request, 'Hubo un error con tu preinscripción. Por favor, revisa los campos.')

    else:
        form = TeacherPreRegistrationForm()

    return render(request, 'teachers/pre_registrations.html', {'form': form})

def pre_registration_success(request):
    """
    Vista para la página de éxito después de la preinscripción.
    """
    return render(request, 'teachers/pre-registrations_success.html')