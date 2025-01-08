from django.contrib.auth import views as auth_views
from django.urls import path
from . import views
from . import views_dashboard

urlpatterns = [
    # Ruta para login personalizada (si estás usando una vista personalizada)
    path('login/', views.user_login, name='login'),
    
    # Ruta para logout usando la vista predeterminada de Django
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Ruta para dashboard (requiere login)
    path('dashboard/', views_dashboard.dashboard, name='dashboard'),
    
    # Ruta para registro de usuario
    path('register/', views.register, name='register'),
]
