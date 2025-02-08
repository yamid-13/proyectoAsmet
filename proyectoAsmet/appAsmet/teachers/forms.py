from django import forms
from django.contrib.auth import get_user_model
from .models import TeacherPreRegistration, CursosTeacher

class TeacherPreRegistrationForm(forms.ModelForm):
    class Meta:
        model = TeacherPreRegistration
        fields = [
            'first_name', 
            'last_name', 
            'email', 
            'specialty', 
            'experience', 
            'documents', 
            'course_name', 
            'course_description', 
            'students_needed', 
            'schedule',
            'course_image' 
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'email': forms.EmailInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'specialty': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'experience': forms.Textarea(attrs={'class': 'form-textarea w-full px-4 py-2 border rounded-md'}),
            'documents': forms.ClearableFileInput(attrs={'class': 'file-input'}),
            'course_name': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'course_description': forms.Textarea(attrs={'class': 'form-textarea w-full px-4 py-2 border rounded-md'}),
            'students_needed': forms.NumberInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'schedule': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'course_image': forms.ClearableFileInput(attrs={'class': 'file-input'}),
        }

    def save(self, commit=True):
        """
        Sobrescribimos el método save para asignar automáticamente un usuario si no existe.
        """
        instance = super().save(commit=False)
        
        # Si no hay un usuario asignado, crear uno automáticamente
        if not instance.user:
            User = get_user_model()
            user = User.objects.create_user(
                username=self.cleaned_data['email'],  
                email=self.cleaned_data['email'],
                password='password_temporal',  
                role='teacher'  
            )
            instance.user = user
        
        if commit:
            instance.save()
        return instance


# Formulario para la creación de cursos (incluye imagen)
class CursosTeacherForm(forms.ModelForm):
    class Meta:
        model = CursosTeacher
        fields = ['name', 'description', 'students_required', 'schedule', 'course_image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'description': forms.Textarea(attrs={'class': 'form-textarea w-full px-4 py-2 border rounded-md'}),
            'students_required': forms.NumberInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'schedule': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border rounded-md'}),
            'course_image': forms.ClearableFileInput(attrs={'class': 'file-input'}),
        }