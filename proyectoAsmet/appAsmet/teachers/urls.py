from django.urls import path
from .views import TeacherListView

app_name = 'teachers'

urlpatterns = [
    path('', TeacherListView.as_view(), name='teacher_list'),
]