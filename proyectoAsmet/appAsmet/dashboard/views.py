from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils.decorators import decorator_from_middleware
from django.middleware.cache import CacheMiddleware


# Vista protegida para el dashboard
@login_required
def dashboard(request):
    """
    Renderiza la página del dashboard.
    - Solo es accesible para usuarios autenticados gracias al decorador @login_required.
    - Si un usuario no autenticado intenta acceder, será redirigido a la página de inicio de sesión.
    """
    return render(request, 'dashboard/dashboard.html')  # Renderiza la plantilla del dashboard  


@decorator_from_middleware(CacheMiddleware)
def dashboard_view(request):
    response = render(request, 'dashboard/dashboard.html')
    response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response