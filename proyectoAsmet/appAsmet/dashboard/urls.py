from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # Ruta para el dashboard general (requiere login)
    path('dashboard/', views.dashboard, name='dashboard'),

    # Ruta para el dashboard específico de estudiantes
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
    
    path('docentes_solicitudes/', views.DocenteSolicitudListView.as_view(), name='docentes_solicitudes'),
    
    path('aprobar_docente/<int:pk>/', views.DocenteDetailView.as_view(), name='aprobar_docente'),
    
    path('teacher-registration-requests/', views.teacher_registration_requests, name='teacher_registration_requests'),
    
    path('approve-teacher/<int:teacher_id>/', views.approve_teacher, name='approve_teacher'),
    
    path('reject-teacher/<int:teacher_id>/', views.reject_teacher, name='reject_teacher'),

]