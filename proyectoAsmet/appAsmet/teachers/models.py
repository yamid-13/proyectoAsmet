from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from datetime import timedelta
from django.db import models
from django_ckeditor_5.fields import CKEditor5Field
from django.contrib.auth import get_user_model
from appAsmet.models import CustomUser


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
            ("can_manage_schedule", "Can manage course schedule"),
            ("can_take_attendance", "can take attendance student"),     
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
    STATUS_CHOICES = [
        ('inscrito', 'Inscrito'),
        ('desinscrito', 'Desinscrito'),
    ]
    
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
    
    def count_attendances(self):
        """ Cuenta las asistencias del estudiante en el curso """
        return self.attendances.filter(status='asistió').count()

    def count_absences(self):
        """ Cuenta las ausencias del estudiante en el curso """
        return self.attendances.filter(status='no_asistió').count()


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
            ('monday', 'Lunes'),
            ('tuesday', 'Martes'),
            ('wednesday', 'Miércoles'),
            ('thursday', 'Jueves'),
            ('friday', 'Viernes'),
            ('saturday', 'Sábado'),
            ('sunday', 'Domingo')
        ]
    )
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.course.name} - {self.day_of_week} {self.start_time} - {self.end_time}"


class Attendance(models.Model):
    enrollment = models.ForeignKey(
        StudentCourseEnrollment,
        on_delete=models.CASCADE,
        related_name='attendances'
    )
    schedule = models.ForeignKey(
        CourseSchedule,
        on_delete=models.CASCADE,
        related_name='attendances'
    )
    date = models.DateField(default=timezone.now)
    status = models.CharField(
        max_length=10,
        choices=[('asistió', 'Asistió'), ('no_asistió', 'No Asistió')],
        default='no_asistió'
    )

    def __str__(self):
        return f"{self.enrollment.student.get_full_name()} - {self.schedule.course.name} ({self.date})"


class CourseMaterial(models.Model):
    MATERIAL_TYPES = [
        ("document", "Documento"),
        ("video", "Video"),
        ("exercise", "Ejercicio"),
        ("guide", "Guía"),
    ]

    VISIBILITY_OPTIONS = [
        ("public", "Público"),
        ("private", "Privado"),
        ("restricted", "Restringido"),
    ]

    course = models.ForeignKey(CursosTeacher, on_delete=models.CASCADE, related_name="materials")
    title = models.CharField(max_length=255)
    description = CKEditor5Field('Descripción', config_name='default')
    file = models.FileField(upload_to="materials/%Y/%m/%d/", blank=True, null=True)
    link = models.URLField(blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    material_type = models.CharField(max_length=20, choices=MATERIAL_TYPES, default="document")
    visibility = models.CharField(max_length=10, choices=VISIBILITY_OPTIONS, default="public")
    
    publish_date = models.DateTimeField(blank=True, null=True)
    expiry_date = models.DateTimeField(blank=True, null=True)
    
    prerequisite = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="next_materials")
    
    views = models.PositiveIntegerField(default=0)
    downloads = models.PositiveIntegerField(default=0)
    
    # Nuevos campos para control de administración
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name="materials_created")
    updated_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name="materials_updated")
    
    deleted_at = models.DateTimeField(blank=True, null=True)
    deleted_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name="materials_deleted")
    is_active = models.BooleanField(default=True)
    
    last_viewed_at = models.DateTimeField(blank=True, null=True)
    last_viewed_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name="materials_viewed")
    file_size = models.PositiveIntegerField(blank=True, null=True, help_text="Tamaño del archivo en bytes")

    def __str__(self):
        return self.title

