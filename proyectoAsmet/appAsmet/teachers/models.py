from django.db import models
from django_ckeditor_5.fields import CKEditor5Field
from django.contrib.auth import get_user_model



# Modelo para la preinscripción de docentes
class TeacherPreRegistration(models.Model):
    """
    Modelo para almacenar los datos de la preinscripción de docentes, 
    estos datos seran enviados para que el admin apruebe 
    su solicitud o preinscripción.
    """
    user = models.OneToOneField(
        get_user_model(), 
        on_delete=models.SET_NULL, 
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
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.specialty}"

    def save(self, *args, **kwargs):
        if self.is_approved and not self.user:
            User = get_user_model()
            user = User.objects.create_user(
                username=self.email,  
                email=self.email,
                password=User.objects.make_random_password(),  
                role='teacher'
            )
            self.user = user
        super().save(*args, **kwargs)


# Modelo para almacenar los docentes aprobados
class Teacher(models.Model):
    """
    Modelo para almacenar los datos del de docentes aprobado,
    este usuario se crea una vez sea aprobado por el admin.
    """
    user = models.OneToOneField(
        get_user_model(), 
        on_delete=models.SET_NULL, 
        related_name='teacher',
        null=True, 
    )
    full_name = models.CharField(max_length=200)
    bio = models.TextField(blank=True, null=True)
    title = models.CharField(max_length=100, blank=True, null=True)
    specialization = models.CharField(max_length=100, blank=True, null=True)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} ({self.title})"


# Modelo para almacenar los cursos
class CursosTeacher(models.Model):
    """
    Modelo para almacenar los cursos disponibles en la plataforma según su estado.
    Este modelo almacena los cursos creados por los docentes una vez sean aprobados por el admin.
    Para crear un curso, el docente debe estar aprobado, de lo contrario no podrá crear un curso.
    """
    STATUS_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('aprobado', 'Aprobado'),
        ('rechazado', 'Rechazado'),
    ]

    name = models.CharField(max_length=200)
    description = CKEditor5Field('Descripción', config_name='default')  # Asegúrate de que este campo exista
    teacher = models.ForeignKey(
        Teacher, 
        on_delete=models.SET_NULL,
        related_name='courses',
        null=True,
    )
    students_required = models.IntegerField(default=0)
    schedule = models.CharField(max_length=100, blank=True, null=True)
    course_image = models.ImageField(upload_to='images/courses/', blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pendiente')
    admin_comments = models.TextField(blank=True, null=True)  # Comentarios del admin
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)  # Guarda la última actualización  
    reject_reason = models.TextField(blank=True, null=True)
    
    # Campo adicional para saber si el curso puede comenzar
    can_start = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    def count_students(self):
        """
        Contamos el número de estudiantes inscritos en este curso.
        """
        return self.enrollments.count()

    def update_can_start(self):
        """
        Actualiza el campo 'can_start' si el número de estudiantes es 10 o más.
        """
        if self.count_students() >= 10:
            self.can_start = True
        else:
            self.can_start = False
        self.save()



class StudentCourseEnrollment(models.Model):
    """
    Modelo para registrar la inscripción de los estudiantes en los cursos.
    """
    student = models.ForeignKey(
        get_user_model(),
        on_delete=models.CASCADE,
        related_name='enrollments'
    )
    course = models.ForeignKey(
        CursosTeacher,
        on_delete=models.CASCADE,
        related_name='enrollments'
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.course.name}"

    # Sobreescribir el método save para actualizar el estado del curso al inscribir a un estudiante
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Después de guardar la inscripción, actualizamos el estado del curso
        self.course.update_can_start()

    
    