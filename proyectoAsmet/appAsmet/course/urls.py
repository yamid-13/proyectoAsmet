from django.urls import path
from . import views 

app_name = 'course'

urlpatterns = [

    # Ruta para dashboard (requiere login)
    path('course/', views.course_view, name='course'),
    
    
]
