from django.urls import path, include
from .views_home import home_view
from django.conf.urls.static import static

urlpatterns = [
     path('', home_view, name='home'),
     path('auth/', include('appAsmet.auth.urls')),
     path('dashboard/', include('appAsmet.dashboard.urls')),
     path('course/', include('appAsmet.course.urls')),
     path('user/', include('appAsmet.user.urls', namespace='user')),
     path('teachers/', include('appAsmet.teachers.urls', namespace='teachers')),
    
     
]


