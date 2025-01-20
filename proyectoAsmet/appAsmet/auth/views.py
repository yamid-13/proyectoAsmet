from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.views.decorators.cache import cache_control
from .forms import LoginForm, UserRegistrationForm
from django.contrib.auth.views import (
    PasswordResetView, PasswordResetDoneView,
    PasswordResetConfirmView, PasswordResetCompleteView
)
from django.urls import reverse_lazy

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
                    return redirect('dashboard:dashboard')
                else:
                    messages.error(request, 'El usuario no está activo.')
            else:
                messages.error(request, 'Credenciales inválidas.')
        else:
            # Muestra errores específicos del formulario en los mensajes
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"Error en {field}: {error}")
    else:
        form = LoginForm()
    return render(request, 'auth/login.html', {'form': form})

# Vista para cerrar sesión
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def user_logout(request):
    """
    Cierra la sesión del usuario y lo redirige al login.
    """
    logout(request)
    return redirect('auth:login')

# Vista para registrar nuevos usuarios
def register(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        if user_form.is_valid():
            new_user = user_form.save(commit=False)
            new_user.set_password(user_form.cleaned_data['password'])
            new_user.save()
            messages.success(request, 'Registro exitoso. Ahora puedes iniciar sesión.')
            return redirect('auth:login')
        else:
            # Itera sobre errores para mostrarlos en mensajes
            for field, errors in user_form.errors.items():
                for error in errors:
                    messages.error(request, f"Error en {field}: {error}")
    else:
        user_form = UserRegistrationForm()
    return render(request, 'auth/register.html', {'user_form': user_form})

# Vistas personalizadas para el restablecimiento de contraseña
class CustomPasswordResetView(PasswordResetView):
    template_name = "auth/password_reset_form.html"
    email_template_name = "auth/password_reset_email.html"
    subject_template_name = "auth/password_reset_subject.txt"
    success_url = reverse_lazy("auth:password_reset_done")

class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = "auth/password_reset_done.html"

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "auth/password_reset_confirm.html"
    success_url = reverse_lazy("auth:password_reset_complete")

class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "auth/password_reset_complete.html"