from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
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
                    messages.success(request, 'Inicio de sesión exitoso.')
                    return redirect('dashboard')  # Redirige al dashboard
                else:
                    messages.error(request, 'El usuario no está activo.')
            else:
                messages.error(request, 'Credenciales incorrectas.')
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')
    else:
        form = LoginForm()
    return render(request, 'pages/login.html', {'form': form})

# Vista para el dashboard (protegida)
@login_required
def dashboard(request):
    return render(request, 'pages/dashboard.html')

# Vista para registrar usuarios
def register(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        if user_form.is_valid():
            # Crear nuevo usuario pero no guardar todavía
            new_user = user_form.save(commit=False)
            new_user.set_password(user_form.cleaned_data['password'])
            new_user.save()
            messages.success(request, 'Registro exitoso. Ahora puedes iniciar sesión.')
            return redirect('login')  # Redirige al login tras el registro
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')
    else:
        user_form = UserRegistrationForm()
    return render(request, 'pages/register.html', {'user_form': user_form})

