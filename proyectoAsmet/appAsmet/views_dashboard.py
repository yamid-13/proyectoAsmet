from django.shortcuts import render
from django.contrib.auth.decorators import login_required


# Vista protegida para el dashboard
@login_required
def dashboard(request):
    """
    Renderiza la página del dashboard.
    - Solo es accesible para usuarios autenticados gracias al decorador @login_required.
    - Si un usuario no autenticado intenta acceder, será redirigido a la página de inicio de sesión.
    """
    return render(request, 'dashboard/dashboard.html')  # Renderiza la plantilla del dashboard