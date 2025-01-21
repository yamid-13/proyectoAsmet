from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # Ruta para el dashboard general (requiere login)
    path('dashboard/', views.dashboard, name='dashboard'),

    # Ruta para el dashboard específico de estudiantes
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
]