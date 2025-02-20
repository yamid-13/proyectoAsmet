from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from .views import CursoListView, CursoCreateView, CursoUpdateView, CursoDeleteView, CursoAprobarView, CursoRechazarView, CursoAprobarConfirmarView



app_name = "course"

urlpatterns = [
    path("", CursoListView.as_view(), name="curso_list"),
    path("crear/", CursoCreateView.as_view(), name="curso_create"),
    path("<int:pk>/editar/", CursoUpdateView.as_view(), name="curso_update"),
    path("<int:pk>/eliminar/", CursoDeleteView.as_view(), name="curso_delete"),
    path("<int:pk>/aprobar/", CursoAprobarView.as_view(), name="curso_aprobar"),
    path('curso/aprobar/confirmar/<int:pk>/', CursoAprobarConfirmarView.as_view(), name='curso_aprobar_confirmar'),
    path("<int:pk>/rechazar/", CursoRechazarView.as_view(), name="curso_rechazar"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)