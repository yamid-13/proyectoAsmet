from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from .views import CursoListView, CursoCreateView, CursoUpdateView, CursoDeleteView, CursoAprobarView, CursoRechazarView, CursoAprobarConfirmarView, DesinscripcionView, RegisterCourseStudentView, ApprovedCoursesListView, CourseDetailView



app_name = "course"

urlpatterns = [
    path("", CursoListView.as_view(), name="curso_list"),
    path('approved-courses/', ApprovedCoursesListView.as_view(), name='approved_courses_list'),
    path('course/<int:pk>/', CourseDetailView.as_view(), name='view_course_details'),
    path('desinscribir/<int:enrollment_id>/', DesinscripcionView.as_view(), name='desinscribir_estudiante'),
    path("crear/", CursoCreateView.as_view(), name="curso_create"),
    path("<int:pk>/editar/", CursoUpdateView.as_view(), name="curso_update"),
    path("<int:pk>/eliminar/", CursoDeleteView.as_view(), name="curso_delete"),
    path("<int:pk>/aprobar/", CursoAprobarView.as_view(), name="curso_aprobar"),
    path('curso/aprobar/confirmar/<int:pk>/', CursoAprobarConfirmarView.as_view(), name='curso_aprobar_confirmar'),
    path("<int:pk>/rechazar/", CursoRechazarView.as_view(), name="curso_rechazar"),
    path('inscribir/', RegisterCourseStudentView.as_view(), name='inscribir_curso'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)