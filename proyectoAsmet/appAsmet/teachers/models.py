from django.db import models
from django.contrib.auth import get_user_model

# Modelo para la preinscripción de docentes
class TeacherPreRegistration(models.Model):
    """
    Modelo para almacenar los datos de la preinscripción de docentes.
    """
    user = models.OneToOneField(get_user_model(), on_delete=models.CASCADE, related_name='teacher_preregistration', null=True, blank=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    specialty = models.CharField(max_length=200)
    experience = models.TextField()
    documents = models.FileField(upload_to='documents/teacher_preregistration/', blank=True, null=True)
    is_approved = models.BooleanField(default=False)  # Aprobado por el administrador
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.specialty}"

# Ya tienes el modelo Teacher, solo debes considerar este paso para crear el flujo
class Teacher(models.Model):
    user = models.OneToOneField(get_user_model(), on_delete=models.CASCADE, related_name='teacher')
    full_name = models.CharField(max_length=200)
    bio = models.TextField(blank=True, null=True)
    title = models.CharField(max_length=100, blank=True, null=True)
    specialization = models.CharField(max_length=100, blank=True, null=True)
    is_approved = models.BooleanField(default=False)  # Campo para aprobación
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} ({self.title})"