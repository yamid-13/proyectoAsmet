from django import forms
from django.contrib.auth import get_user_model
from .models import CourseSchedule, TeacherPreRegistration, CursosTeacher, Teacher
from django.core.exceptions import ValidationError
from django_ckeditor_5.widgets import CKEditor5Widget  # Importamos el widget de CKEditor 5
import re
from django.utils.html import strip_tags

class TeacherPreRegistrationForm(forms.ModelForm):
    class Meta:
        model = TeacherPreRegistration
        fields = [
            'first_name', 
            'last_name', 
            'email', 
            'specialty', 
            'experience', 
            'documents'
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'email': forms.EmailInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'specialty': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'experience': CKEditor5Widget(config_name='default'),
            'documents': forms.ClearableFileInput(attrs={'class': 'file-input'}),
        }

    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')
        if not first_name:
            raise ValidationError('El nombre es obligatorio.')
        if not re.match(r'^[A-Za-záéíóúÁÉÍÓÚñÑ\s]+$', first_name):
            raise ValidationError('El nombre solo puede contener letras y espacios.')
        return first_name

    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')
        if not last_name:
            raise ValidationError('El apellido es obligatorio.')
        if not re.match(r'^[A-Za-záéíóúÁÉÍÓÚñÑ\s]+$', last_name):
            raise ValidationError('El apellido solo puede contener letras y espacios.')
        return last_name   
    
    def clean_email(self):
        email = self.cleaned_data.get('email')

        # Verificar si el correo ya está en una preinscripción
        if TeacherPreRegistration.objects.filter(email=email).exists():
            raise ValidationError('Ya existe una preinscripción con este correo electrónico.')

        # Verificar si el correo pertenece a un docente aprobado
        if Teacher.objects.filter(user__email=email, is_approved=True).exists():
            raise ValidationError('Este usuario ya ha sido aprobado y registrado. No puedes volver a preinscribirte.')

        return email
    
    def clean_experience(self):
        experience = self.cleaned_data.get('experience')
        return strip_tags(experience)  # Elimina todas las etiquetas HTML
    

class CursosTeacherForm(forms.ModelForm):
    class Meta:
        model = CursosTeacher
        fields = ['name', 'description', 'students_required', 'schedule', 'course_image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'description': CKEditor5Widget(config_name='default'),
            'students_required': forms.NumberInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'schedule': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'course_image': forms.ClearableFileInput(attrs={'class': 'file-input'}),
        }

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if not name:
            raise ValidationError('El nombre del curso es obligatorio.')
        if not re.match(r'^[A-Za-záéíóúÁÉÍÓÚñÑ\s]+$', name):
            raise ValidationError('El nombre del curso solo puede contener letras y espacios.')
        return name

    def clean_students_required(self):
        students_required = self.cleaned_data.get('students_required')
        if students_required < 1:
            raise ValidationError('El número de estudiantes requeridos debe ser al menos 1.')
        return students_required

