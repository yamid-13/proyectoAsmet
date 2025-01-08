from django.contrib.auth import views as auth_views
from django.urls import path, include

urlpatterns = [
     path('auth/', include('appAsmet.auth.urls')),
     path('dashboard/', include('appAsmet.dashboard.urls')),
]
