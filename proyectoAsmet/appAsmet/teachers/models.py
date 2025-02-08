from django.db import models
from django.contrib.auth import get_user_model

# Modelo para la preinscripción de docentes
class TeacherPreRegistration(models.Model):
    """
    Modelo para almacenar los datos de la preinscripción de docentes.
    """
    user = models.OneToOneField(
        get_user_model(), 
        on_delete=models.CASCADE, 
        related_name='teacher_preregistration', 
        null=True, 
        blank=True
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    specialty = models.CharField(max_length=200)
    experience = models.TextField()
    documents = models.FileField(upload_to='documents/teacher_preregistration/', blank=True, null=True)
    course_name = models.CharField(max_length=200, default='Curso no especificado', blank=True)
    course_description = models.TextField(default='Descripción no disponible', blank=True)
    students_needed = models.IntegerField(default=0)  # Cantidad de estudiantes necesarios para iniciar el curso
    schedule = models.CharField(max_length=100, blank=True, null=True)  # Jornada en la que se dictará el curso
    is_approved = models.BooleanField(default=False)  # Aprobado por el administrador
    course_image = models.ImageField(upload_to='images/courses/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.specialty} - {self.course_name}"

    def save(self, *args, **kwargs):
        """
        Sobrescribimos el método save para asignar automáticamente un usuario si no existe.
        """
        if not self.user:
            User = get_user_model()
            user = User.objects.create_user(
                username=self.email,  # Usar el email como nombre de usuario
                email=self.email,
                password='password_temporal',  # Puedes generar una contraseña temporal
                role='teacher'  # Asignar el rol de docente
            )
            self.user = user
        super().save(*args, **kwargs)


# Modelo para almacenar los docentes aprobados
class Teacher(models.Model):
    user = models.OneToOneField(
        get_user_model(), 
        on_delete=models.CASCADE, 
        related_name='teacher'
    )
    full_name = models.CharField(max_length=200)
    bio = models.TextField(blank=True, null=True)
    title = models.CharField(max_length=100, blank=True, null=True)
    specialization = models.CharField(max_length=100, blank=True, null=True)
    course_name = models.CharField(max_length=200, default='Curso no especificado', blank=True, null=True)
    course_description = models.TextField(default='Sin descripción', blank=True, null=True)
    is_approved = models.BooleanField(default=False)  # Campo para aprobación
    course_image = models.ImageField(upload_to='images/courses/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} ({self.title}) - {self.course_name}"


# Modelo para almacenar los cursos
class CursosTeacher(models.Model):
    """
    Modelo para almacenar los cursos disponibles en la plataforma.
    """
    name = models.CharField(max_length=200)
    description = models.TextField()
    teacher = models.ForeignKey(
        Teacher, 
        on_delete=models.CASCADE, 
        related_name='courses'
    )  # Relación con el docente
    students_required = models.IntegerField(default=0)  # Estudiantes requeridos
    schedule = models.CharField(max_length=100, blank=True, null=True)  # Jornada del curso
    course_image = models.ImageField(upload_to='images/courses/', blank=True, null=True)  # Imagen del curso

    def __str__(self):
        return self.name