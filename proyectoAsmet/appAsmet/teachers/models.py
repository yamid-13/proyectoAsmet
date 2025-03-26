from django.utils import timezone
from datetime import timedelta
from django.db import models
from django_ckeditor_5.fields import CKEditor5Field
from django.contrib.auth import get_user_model


# Modelo para la preinscripción de docentes
class TeacherPreRegistration(models.Model):
    """
    Modelo para almacenar los datos de la preinscripción de docentes, 
    estos datos serán enviados para que el admin apruebe 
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
    experience = CKEditor5Field('Experiencia', config_name='default')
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
    Modelo para almacenar los datos de docentes aprobados.
    """
    user = models.OneToOneField(
        get_user_model(), 
        on_delete=models.CASCADE,  # Eliminación en cascada si el usuario es eliminado
        related_name='teacher'
    )
    full_name = models.CharField(max_length=200)
    bio = models.TextField(blank=True, null=True)
    title = models.CharField(max_length=100, blank=True, null=True)
    specialization = models.CharField(max_length=100, blank=True, null=True)
    is_approved = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)  # Soft delete
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        permissions = [
            ("approve_teacher", "Can approve teacher"),
            ("reject_teacher", "Can reject teacher"),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.title})"

    def delete(self, *args, **kwargs):
        """ Soft delete: en lugar de eliminar, desactiva el registro """
        self.is_active = False
        self.save()


# Modelo para almacenar los cursos
class CursosTeacher(models.Model):
    STATUS_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('aprobado', 'Aprobado'),
        ('rechazado', 'Rechazado'),
    ]

    MODALITY_CHOICES = [
        ('presencial', 'Presencial'),
        ('virtual', 'Virtual'),
        ('finSemana', 'Fin_de_semana'),
    ]

    LEVEL_CHOICES = [
        ('basico', 'Básico'),
        ('intermedio', 'Intermedio'),
        ('avanzado', 'Avanzado'),
    ]

    CATEGORY_CHOICES = [
        ('programacion', 'Programación'),
        ('matematicas', 'Matemáticas'),
        ('arte', 'Arte'),
        ('ciencia', 'Ciencia'),
    ]

    name = models.CharField(max_length=200)
    description = CKEditor5Field('Descripción', config_name='default')
    teacher = models.ForeignKey(
        Teacher, 
        on_delete=models.CASCADE,  
        related_name='courses'
    )
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='programacion')
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='basico')
    duration = models.PositiveIntegerField(default=150)  # 10 horas por defecto
    modality = models.CharField(max_length=10, choices=MODALITY_CHOICES, default='virtual')  # Nuevo campo
    start_date = models.DateField(default=timezone.now)  # Nuevo campo
    end_date = models.DateField(default=timezone.now() + timedelta(days=30))  # 30 días después de la creación
    course_image = models.ImageField(upload_to='images/courses/', blank=True, null=True)
    students_required = models.PositiveIntegerField(default=0)  
    schedule = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pendiente')
    admin_comments = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    reject_reason = models.TextField(blank=True, null=True)
    teacher_confirmed_start = models.BooleanField(default=False)  # Nuevo campo


    def __str__(self):
        return self.name


    def count_students(self):
        """ Retorna el número de estudiantes inscritos en el curso. """
        return self.enrollments.count()

    def can_start(self):
        """ Retorna True si el curso tiene al menos 10 estudiantes inscritos. """
        return self.count_students() >= 10
    
    def update_can_start(self):
        """Verifica si el curso cumple con el mínimo de estudiantes y actualiza su estado."""
        if self.count_students() >= 10 and self.status != "aprobado":
            self.status = "pendiente_confirmacion"  # Nuevo estado antes de la aprobación final del docente
            self.save()

            
    def is_full(self):
        """ Verifica si el curso ha alcanzado 10 o más estudiantes inscritos. """
        return self.count_students() >= 10  
    
    @property
    def count_students_property(self):
        return self.count_students()      


class CoursePrerequisite(models.Model):
    course = models.ForeignKey(
        CursosTeacher,
        on_delete=models.CASCADE,
        related_name='prerequisites'
    )
    prerequisite = models.ForeignKey(
        CursosTeacher,
        on_delete=models.CASCADE,
        related_name='required_by'
    )

    def __str__(self):
        return f"{self.course.name} requiere {self.prerequisite.name}"


class CourseReview(models.Model):
    student = models.ForeignKey(
        get_user_model(),
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    course = models.ForeignKey(
        CursosTeacher,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    rating = models.PositiveIntegerField(default=1, choices=[(i, i) for i in range(1, 6)])  # 1-5 estrellas
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.get_full_name()} - {self.course.name} ({self.rating}⭐)"


# Modelo para registrar la inscripción de estudiantes en cursos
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


class CourseSchedule(models.Model):
    """
    Modelo para gestionar el horario de clases de un curso.
    """
    course = models.ForeignKey(
        CursosTeacher,
        on_delete=models.CASCADE,
        related_name='schedules'
    )
    day_of_week = models.CharField(
        max_length=10,
        choices=[
            ('lunes', 'Lunes'),
            ('martes', 'Martes'),
            ('miercoles', 'Miércoles'),
            ('jueves', 'Jueves'),
            ('viernes', 'Viernes'),
            ('sabado', 'Sábado'),
            ('domingo', 'Domingo')
        ]
    )
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.course.name} - {self.day_of_week} {self.start_time} - {self.end_time}"

