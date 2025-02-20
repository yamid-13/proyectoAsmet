from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.views.decorators.cache import cache_control
from django.core.exceptions import PermissionDenied
from django.contrib.auth.views import (PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView)
from django.urls import reverse_lazy
from .forms import LoginForm, UserRegistrationForm
from appAsmet.models import CustomUser


# Vista para iniciar sesión
def user_login(request):
    """
    Vista que maneja el inicio de sesión de los usuarios.
    Si el formulario es válido, se autentica al usuario y se redirige según su rol.
    Si las credenciales son incorrectas, se muestran mensajes de error.
    """
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            try:
                user = CustomUser.objects.get(email=cd['email'])
                user = authenticate(request, username=user.email, password=cd['password'])  # Autenticación con email
            except CustomUser.DoesNotExist:
                user = None

            if user:
                if user.is_active:
                    login(request, user)

                    # Redirección basada en el rol del usuario
                    if user.role == 'student':
                        return redirect('dashboard:student_dashboard')

                    elif user.role == 'teacher':
                        return redirect('dashboard:teacher_dashboard')

                    elif user.is_staff or user.role == 'admin':
                        return redirect('dashboard:dashboard')
                    else:
                        messages.error(request, 'No tienes acceso a esta plataforma.')
                        return redirect('auth:login')
                else:
                    messages.error(request, 'El usuario no está activo.')
            else:
                messages.error(request, 'Credenciales inválidas.')
        else:
            messages.error(request, "Por favor corrige los errores en el formulario.")
    else:
        form = LoginForm()
    return render(request, 'auth/login.html', {'form': form})   


# Vista para cerrar sesión
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def user_logout(request):
    """
    Vista para cerrar sesión del usuario.
    Utiliza la decoración @cache_control para evitar que se cachee la vista.
    Redirige a la página de inicio de sesión después de cerrar sesión.
    """
    logout(request)
    return redirect('auth:login')


def register(request):
    """
    Vista para registrar nuevos usuarios.
    Si el formulario de registro es válido, crea un nuevo usuario y lo guarda.
    Los usuarios con rol 'student' inician sesión automáticamente después de registrarse.
    """
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)

        if user_form.is_valid():
            # Guardamos el nuevo usuario, pero no commit todavía
            new_user = user_form.save(commit=False)

            # Validamos que el rol sea 'admin' solo si el usuario es superusuario
            if new_user.role == 'admin' and not request.user.is_superuser:
                messages.error(request, "No tienes permiso para crear un administrador.")
                return redirect('auth:register')

            # Guardamos el usuario y la contraseña
            new_user.set_password(user_form.cleaned_data['password'])
            new_user.save()

            # Si el rol es estudiante, lo logueamos automáticamente
            if new_user.role == 'student':
                login(request, new_user)
                return redirect('dashboard:student_dashboard')

            messages.success(request, 'Registro exitoso. Ahora puedes iniciar sesión.')
            return redirect('auth:login')

        else:
            # En caso de errores, mostramos los mensajes
            messages.error(request, "Por favor corrige los errores en el formulario.")
            for field in user_form:
                for error in field.errors:
                    print(f"Error en {field.name}: {error}")
            
    else:
        user_form = UserRegistrationForm()

    return render(request, 'auth/register.html', {'user_form': user_form})


# Función para verificar roles
def check_role(user, role):
    """
    Verifica si un usuario tiene el rol adecuado.
    Si no, se lanza una excepción PermissionDenied.
    """
    if user.role != role:
        raise PermissionDenied


# Vista personalizada para restablecer la contraseña
class CustomPasswordResetView(PasswordResetView):
    """
    Vista personalizada para el formulario de restablecimiento de contraseña.
    Define una plantilla personalizada y la URL de éxito.
    """
    template_name = 'auth/password_reset_form.html'
    email_template_name = 'auth/password_reset_email.html'
    success_url = reverse_lazy('auth:password_reset_done')


# Vista personalizada para confirmar que el email fue enviado
class CustomPasswordResetDoneView(PasswordResetDoneView):
    """
    Vista que confirma que el email de restablecimiento de contraseña ha sido enviado.
    Utiliza una plantilla personalizada para mostrar la confirmación.
    """
    template_name = 'auth/password_reset_done.html'


# Vista personalizada para confirmar la nueva contraseña
class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    """
    Vista para confirmar la nueva contraseña después de que el usuario haya seguido el enlace del correo.
    Define una plantilla personalizada y la URL de éxito.
    """
    template_name = 'auth/password_reset_confirm.html'
    success_url = reverse_lazy('auth:password_reset_complete')


# Vista personalizada para completar el restablecimiento de contraseña
class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    """
    Vista que indica que el proceso de restablecimiento de contraseña se ha completado.
    Utiliza una plantilla personalizada para la confirmación final.
    """
    template_name = 'auth/password_reset_complete.html'