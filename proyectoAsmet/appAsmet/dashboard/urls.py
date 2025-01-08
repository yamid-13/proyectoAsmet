from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [

    # Ruta para dashboard (requiere login)
    path('dashboard/', views.dashboard, name='dashboard'),
    
    
]
