from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import cache_control
from appAsmet.models import CustomUser

@login_required
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def dashboard(request):
    """
    Renderiza la página del dashboard general.
    """
    total_usuarios = CustomUser.objects.count()  # Total de usuarios registrados
    total_cursos = 5  # Reemplaza con tu lógica para contar cursos desde tu modelo

    context = {
        'total_usuarios': total_usuarios,
        'total_cursos': total_cursos,
    }
    return render(request, 'dashboard/dashboard.html', context)

@login_required
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def student_dashboard(request):
    """
    Renderiza el dashboard específico para estudiantes.
    """
    if request.user.role != 'student':
        return render(request, 'errors/403.html', status=403)  # Página de error si no es estudiante

    # Lógica para mostrar los cursos disponibles
    available_courses = [
        {'name': 'Curso de Python', 'description': 'Introducción a Python para principiantes'},
        {'name': 'Curso de Django', 'description': 'Aprende a desarrollar con Django'},
    ]

    context = {
        'available_courses': available_courses,
    }
    return render(request, 'dashboard/student_dashboard.html', context)