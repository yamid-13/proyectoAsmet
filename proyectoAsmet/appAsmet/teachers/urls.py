from django.urls import include, path
from . import views

app_name = 'teachers'

urlpatterns = [
    # Ruta para la preinscripción de docentes
    path('pre-inscripcion/', views.TeacherPreRegistrationView.as_view(), name='teacher_pre_registration'),

    # Ruta para la página de éxito de la preinscripción
    path('pre-inscripcion-exito/', views.PreRegistrationSuccessView.as_view(), name='pre_registration_success'),
    
    path('crear-curso/', views.CreateCourseView.as_view(), name='create_course'),
    
    path('impartir-curso/<int:curso_id>/', views.StartCourseView.as_view(), name='start_course'),
    
    path('tomar-asistencia/<int:course_id>/', views.TakeAttendanceView.as_view(), name='take_attendance'),  
     
]