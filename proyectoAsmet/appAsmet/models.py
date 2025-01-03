from django.db import models

class Curso(models.Model):
    nombre = models.CharField(max_length=100)
    duracion = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre 

class Estudiante(models.Model):
    nombre = models.CharField(max_length=100)
    edad = models.IntegerField()
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, related_name="curso")

    def __str__(self):
        return self.nombre    
