from django import forms
from django.contrib.auth import get_user_model
from .models import TeacherPreRegistration, CursosTeacher
from django.core.exceptions import ValidationError
from django_ckeditor_5.widgets import CKEditor5Widget  # Importamos el widget de CKEditor 5
import re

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
            'experience': forms.Textarea(attrs={'class': 'form-textarea w-full px-4 py-2 border rounded-md'}),
            'documents': forms.ClearableFileInput(attrs={'class': 'file-input'}),
        }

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
