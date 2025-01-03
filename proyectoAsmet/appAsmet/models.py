from django.db import models

class User(models.Model):
    nombre = models.CharField(max_length=100)
    duracion = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre 

class Registro(models.Model):
    nombre = models.CharField(max_length=100)
    edad = models.IntegerField()
    user = models.ForeignKey(Registro, on_delete=models.CASCADE, related_name="registro")

    def __str__(self):
        return self.nombre    
