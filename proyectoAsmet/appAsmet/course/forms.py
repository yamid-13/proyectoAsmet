from django import forms
from appAsmet.models import Curso

# Formulario para crear y editar cursos. Permite ingresar nombre, descripción, duración e imagen del curso.
# Los campos incluyen widgets personalizados para mejorar la apariencia y la experiencia del usuario.
class CursoForm(forms.ModelForm):
    class Meta:
        model = Curso
        fields = ['nombre', 'descripcion', 'duracion', 'imagen']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'block w-full px-4 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-sm',
                'placeholder': 'Nombre del curso'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'block w-full px-4 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-sm',
                'rows': 3,
                'placeholder': 'Descripción del curso'
            }),
            'duracion': forms.NumberInput(attrs={
                'class': 'block w-full px-4 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-sm',
                'placeholder': 'Duración en horas'
            }),
            'imagen': forms.ClearableFileInput(attrs={
                'class': 'block w-full px-4 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-sm',
            }),
        }
