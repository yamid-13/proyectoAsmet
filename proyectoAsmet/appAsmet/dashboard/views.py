from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.views.decorators.cache import cache_control

@login_required
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def dashboard(request):
    """
    Renderiza la página del dashboard.
    """
    total_usuarios = User.objects.count()  # Total de usuarios registrados
    total_cursos = 5  # Reemplaza con tu lógica para contar cursos desde tu modelo

    context = {
        'total_usuarios': total_usuarios,
        'total_cursos': total_cursos,
    }
    return render(request, 'dashboard/dashboard.html', context)