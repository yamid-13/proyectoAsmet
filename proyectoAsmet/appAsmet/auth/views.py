from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.views.decorators.cache import cache_control
from django.core.exceptions import PermissionDenied
from django.contrib.auth.views import (
    PasswordResetView, PasswordResetDoneView,
    PasswordResetConfirmView, PasswordResetCompleteView
)
from django.urls import reverse_lazy
from .forms import LoginForm, UserRegistrationForm


# Vista para iniciar sesión
def user_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            user = authenticate(request, username=cd['username'], password=cd['password'])
            if user:
                if user.is_active:
                    login(request, user)
                    
                    # Redirección basada en el rol del usuario
                    if user.role == 'student':
                        return redirect('dashboard:student_dashboard')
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
    logout(request)
    return redirect('auth:login')


# Vista para registrar nuevos usuarios
def register(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        if user_form.is_valid():
            new_user = user_form.save(commit=False)
            if new_user.role == 'admin' and not request.user.is_superuser:
                messages.error(request, "No tienes permiso para crear un administrador.")
                return redirect('auth:register')
            new_user.set_password(user_form.cleaned_data['password'])
            new_user.save()

            # Si el usuario es un estudiante, iniciar sesión automáticamente y redirigir
            if new_user.role == 'student':
                login(request, new_user)
                return redirect('dashboard:student_dashboard')

            messages.success(request, 'Registro exitoso. Ahora puedes iniciar sesión.')
            return redirect('auth:login')
        else:
            # Imprime los errores de validación en la consola para depuración
            print(user_form.errors)
            messages.error(request, "Por favor corrige los errores en el formulario.")
    else:
        user_form = UserRegistrationForm()
    return render(request, 'auth/register.html', {'user_form': user_form})


# Función para verificar roles
def check_role(user, role):
    if user.role != role:
        raise PermissionDenied


# Vista personalizada para restablecer la contraseña
class CustomPasswordResetView(PasswordResetView):
    template_name = 'auth/password_reset_form.html'
    email_template_name = 'auth/password_reset_email.html'
    success_url = reverse_lazy('auth:password_reset_done')


# Vista personalizada para confirmar que el email fue enviado
class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'auth/password_reset_done.html'


# Vista personalizada para confirmar la nueva contraseña
class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'auth/password_reset_confirm.html'
    success_url = reverse_lazy('auth:password_reset_complete')


# Vista personalizada para completar el restablecimiento de contraseña
class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'auth/password_reset_complete.html'