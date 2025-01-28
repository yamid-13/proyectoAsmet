from django.db import models
from appAsmet.models import CustomUser  # Para asociar el profesor con un usuario existente

class Teacher(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='teacher')
    full_name = models.CharField(max_length=200)  # Nombre completo del profesor
    bio = models.TextField(blank=True, null=True)  # Biografía del profesor
    title = models.CharField(max_length=100, blank=True, null=True)  # Título académico o profesional
    specialization = models.CharField(max_length=100, blank=True, null=True)  # Especialización
    created_at = models.DateTimeField(auto_now_add=True)  # Fecha de creación del perfil de profesor

    def __str__(self):
        return f"{self.full_name} ({self.title})"

    class Meta:
        ordering = ['full_name']  # Ordenar por nombre