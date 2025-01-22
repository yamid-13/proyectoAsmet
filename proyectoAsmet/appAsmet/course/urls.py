from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from .views import CursoListView, CursoCreateView, CursoUpdateView, CursoDeleteView

app_name = 'course'

urlpatterns = [
    # Listado de cursos
    path('', CursoListView.as_view(), name='curso_list'),
    
    # Crear un curso
    path('create/', CursoCreateView.as_view(), name='curso_create'),

    # Actualizar un curso
    path('update/<int:pk>/', CursoUpdateView.as_view(), name='curso_update'),

    # Eliminar un curso
    path('delete/<int:pk>/', CursoDeleteView.as_view(), name='curso_delete'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)