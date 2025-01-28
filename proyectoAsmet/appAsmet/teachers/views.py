from django.views.generic import ListView
from .models import Teacher  # Asegúrate de que el modelo Teacher esté definido en models.py

class TeacherListView(ListView):
    model = Teacher  # Usamos el modelo Teacher que deberías haber creado en models.py
    template_name = 'teachers/teacher_list.html'  # Template a utilizar
    context_object_name = 'teachers'  # Nombre con el que se pasará la lista al template