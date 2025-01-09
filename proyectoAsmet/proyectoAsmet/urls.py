from django.contrib import admin
from django.urls import path, include
#from django.urls import auth, dashb

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('appAsmet.urls')),

    
]
