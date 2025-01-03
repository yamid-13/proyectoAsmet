from django.urls import path
from . import views

urlpatterns = [
    path('cursos/', views.cursos_views, name='cursos_views'),
]