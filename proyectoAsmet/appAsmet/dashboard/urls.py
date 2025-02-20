from django.urls import path
from . import views
from .views import HistorialSolicitudesView, CreateCourseView, ApproveCoursesView, ApproveCourseDetailView

app_name = 'dashboard'

urlpatterns = [
    # Ruta para el Dashboard general (requiere login)
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),

    # Ruta para el Dashboard específico de estudiantes
    path('student-dashboard/', views.StudentDashboardView.as_view(), name='student_dashboard'),

    path('teacher-dashboard/', views.TeachersDashboardView.as_view(), name='teacher_dashboard'),

    # Ruta para ver las solicitudes de docentes
    path('docentes_solicitudes/', views.DocenteSolicitudListView.as_view(), name='docentes_solicitudes'),

    # Ruta para aprobar o ver el detalle de un docente
    path('aprobar_docente/<int:pk>/', views.DocenteDetailView.as_view(), name='aprobar_docente'),

    # Ruta para ver las solicitudes de registro de docentes pendientes (solo para admin)
    path('teacher-registration-requests/', views.TeacherRegistrationRequestsView.as_view(), name='teacher_registration_requests'),
    
    # Ruta para aprobar a un docente específico
    path('approve-teacher/<int:pk>/', views.ApproveTeacherView.as_view(), name='approve_teacher'),
    
    # Ruta para rechazar a un docente específico
    path('reject-teacher/<int:pk>/', views.RejectTeacherView.as_view(), name='reject_teacher'),
    
    path('historial-solicitudes/', HistorialSolicitudesView.as_view(), name='historial_solicitudes'),
    
    path('crear-curso/', CreateCourseView.as_view(), name='crear_curso'),
    
    path('cursos/pendientes/', ApproveCoursesView.as_view(), name="approve_courses"),
    
    path('cursos/revision/<int:pk>/', ApproveCourseDetailView.as_view(), name="approve_course_detail"),


]