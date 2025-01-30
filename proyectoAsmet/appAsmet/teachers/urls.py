from django.urls import path
from . import views

app_name = 'teacher'

urlpatterns = [
    path('pre-registration/', views.teacher_pre_registration, name='teacher_pre_registration'),
    path('pre-registration/success/', views.pre_registration_success, name='pre_registration_success'),
]