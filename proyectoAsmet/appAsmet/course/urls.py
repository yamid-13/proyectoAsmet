from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from .views import CourseDetailStudentView, CourseDashboardView, CourseMaterialView, CourseScheduleView, CursoListView, CursoCreateView, CursoUpdateView, CursoDeleteView, CursoAprobarView, CursoRechazarView, CursoAprobarConfirmarView, DeleteCourseMaterialView, DeleteScheduleView, DesinscripcionView, ManageStudentsView, MisCursosView, RegisterCourseStudentView, ApprovedCoursesListView, CourseDetailView, RegisterMaterialView, UpdateCourseMaterialView, MaterialStatisticsView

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
    path('mis-cursos/', MisCursosView.as_view(), name='mis_cursos'),
    path('mis-cursos/detalle/<int:pk>/', CourseDetailStudentView.as_view(), name='detalle_curso_estudiante'),
    path('curso/<int:curso_id>/horario/', CourseScheduleView.as_view(), name='course_schedule'),
    path('curso/horario/<int:schedule_id>/eliminar/', DeleteScheduleView.as_view(), name='delete_schedule'),
    path('curso/<int:pk>/dashboard/', CourseDashboardView.as_view(), name='course_dashboard'),
    path("course/<int:course_id>/material/", CourseMaterialView.as_view(), name="course_material"),
    path('course/<int:course_id>/material/<int:pk>/delete/', DeleteCourseMaterialView.as_view(), name='delete_material'),
    path('course/<int:course_id>/material/<int:pk>/edit/',UpdateCourseMaterialView.as_view(),name='edit_material'),
    path('material/<int:material_id>/register-view/', RegisterMaterialView.as_view(), name='register_material_view'),
    path('material/<int:material_id>/stats/', MaterialStatisticsView.as_view(), name='material_stats'),
    path('curso/<int:course_id>/administrar-estudiantes/', ManageStudentsView.as_view(), name='manage_students'),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
