from django.contrib.auth import views as auth_views
from django.urls import path, include
from .views_home import home_view

urlpatterns = [
     path('', home_view, name='home'),
     path('auth/', include('appAsmet.auth.urls')),
     path('dashboard/', include('appAsmet.dashboard.urls')),
]
