from django.urls import path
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