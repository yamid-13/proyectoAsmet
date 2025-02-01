from django import forms
from django.contrib.auth import get_user_model
from .models import TeacherPreRegistration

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
            'image'
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'}),
            'email': forms.EmailInput(attrs={'class': 'form-input w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'}),
            'specialty': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'}),
            'experience': forms.Textarea(attrs={'class': 'form-textarea w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'}),
            'documents': forms.ClearableFileInput(attrs={'class': 'form-input w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'}),
            'course_name': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'}),
            'course_description': forms.Textarea(attrs={'class': 'form-textarea w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'}),
            'students_needed': forms.NumberInput(attrs={'class': 'form-input w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'}),
            'schedule': forms.TextInput(attrs={'class': 'form-input w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-input w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'}),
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
                username=self.cleaned_data['email'],  # Usar el email como nombre de usuario
                email=self.cleaned_data['email'],
                password='password_temporal',  # Puedes generar una contraseña temporal
                role='teacher'  # Asignar el rol de docente
            )
            instance.user = user
        
        if commit:
            instance.save()
        return instance