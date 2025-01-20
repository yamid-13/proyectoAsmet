from django.urls import path
from .views import UserListView, UserCreateView, UserUpdateView, UserDeleteView
from . import views

app_name = 'user'

urlpatterns = [
    path('usuarios/', UserListView.as_view(), name='user_list'),
    path('usuarios/nuevo/', UserCreateView.as_view(), name='user_create'),
    path('usuarios/<int:pk>/editar/', UserUpdateView.as_view(), name='user_update'),
    path('usuarios/<int:pk>/eliminar/', UserDeleteView.as_view(), name='user_delete'),
]

