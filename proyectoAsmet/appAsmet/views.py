from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import LoginForm, UserRegistrationForm

# Vista para iniciar sesión
def user_login(request):
    """
    Maneja el inicio de sesión de los usuarios.
    - Si se envía un formulario POST, valida los datos ingresados.
    - Si las credenciales son correctas y el usuario está activo, lo autentica e inicia sesión.
    - Redirige al dashboard tras el inicio de sesión exitoso.
    - Si hay errores (credenciales inválidas o formulario incorrecto), los muestra como mensajes.
    - Si es un GET, renderiza el formulario vacío para iniciar sesión.
    """
    if request.method == 'POST':  # Verifica si el formulario fue enviado
        form = LoginForm(request.POST)  # Crea una instancia del formulario con los datos enviados
        if form.is_valid():  # Valida el formulario
            cd = form.cleaned_data  # Obtiene los datos validados
            user = authenticate(request, username=cd['username'], password=cd['password'])  # Autentica al usuario
            if user:  # Si las credenciales son correctas
                if user.is_active:  # Comprueba si el usuario está activo
                    login(request, user)  # Inicia sesión para el usuario autenticado
                    messages.success(request, 'Inicio de sesión exitoso.')  # Mensaje de éxito
                    return redirect('dashboard')  # Redirige al dashboard
                else:
                    messages.error(request, 'El usuario no está activo.')  # Usuario inactivo
            else:
                messages.error(request, 'Credenciales incorrectas.')  # Usuario o contraseña incorrectos
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')  # Error en el formulario
    else:  # Si es una solicitud GET
        form = LoginForm()  # Crea un formulario vacío
    return render(request, 'registration/login.html', {'form': form})  # Renderiza la plantilla con el formulario

# Vista protegida para el dashboard
@login_required
def dashboard(request):
    """
    Renderiza la página del dashboard.
    - Solo es accesible para usuarios autenticados gracias al decorador @login_required.
    - Si un usuario no autenticado intenta acceder, será redirigido a la página de inicio de sesión.
    """
    return render(request, 'dashboard/dashboard.html')  # Renderiza la plantilla del dashboard


# Vista para registrar nuevos usuarios
def register(request):
    """
    Gestiona el registro de nuevos usuarios.
    - Si se envía un formulario POST, valida los datos proporcionados.
    - Si los datos son válidos, crea un nuevo usuario y le asigna una contraseña segura.
    - Redirige al inicio de sesión tras el registro exitoso.
    - Si es un GET, renderiza un formulario vacío para el registro.
    """
    if request.method == 'POST':  # Comprueba si se envió el formulario
        user_form = UserRegistrationForm(request.POST)  # Instancia el formulario con los datos enviados
        if user_form.is_valid():  # Valida el formulario
            # Crea un nuevo objeto usuario, pero no lo guarda todavía
            new_user = user_form.save(commit=False)
            # Asigna una contraseña segura al usuario
            new_user.set_password(user_form.cleaned_data['password'])
            new_user.save()  # Guarda el usuario en la base de datos
            messages.success(request, 'Registro exitoso. Ahora puedes iniciar sesión.')  # Mensaje de éxito
            return redirect('login')  # Redirige al login tras el registro exitoso
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')  # Mensaje de error
    else:  # Si es una solicitud GET
        user_form = UserRegistrationForm()  # Crea un formulario vacío
    return render(request, 'registration/register.html', {'user_form': user_form})  # Renderiza la plantilla con el formulario