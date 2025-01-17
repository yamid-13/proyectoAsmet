from django.contrib.auth import views as auth_views
from django.urls import path
from . import views
from .views import (
    CustomPasswordResetView, CustomPasswordResetDoneView,
    CustomPasswordResetConfirmView, CustomPasswordResetCompleteView
)

app_name = 'auth'

urlpatterns = [
    # Ruta para login personalizada (si estás usando una vista personalizada)
    path('login/', views.user_login, name='login'),
    
    # Ruta para logout usando la vista predeterminada de Django
    path('logout/', auth_views.LogoutView.as_view(next_page='/auth/login'), name='logout'),
    
    # Ruta para registro de usuario
    path('register/', views.register, name='register'),
    
    path("password_reset/", CustomPasswordResetView.as_view(), name="password_reset"),
    
    path("password_reset/done/", CustomPasswordResetDoneView.as_view(), name="password_reset_done"),
    
    path("reset/<uidb64>/<token>/", CustomPasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    
    path("reset/done/", CustomPasswordResetCompleteView.as_view(), name="password_reset_complete"),
]

