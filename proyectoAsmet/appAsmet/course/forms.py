from django import forms
from appAsmet.teachers.models import CourseSchedule, CursosTeacher, Teacher

class CursoForm(forms.ModelForm):
    class Meta:
        model = CursosTeacher 
        fields = ['name', 'description', 'students_required', 'schedule', 'course_image']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'block w-full px-4 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-sm',
                'placeholder': 'Nombre del curso'
            }),
            'description': forms.Textarea(attrs={
                'class': 'block w-full px-4 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-sm',
                'rows': 3,
                'placeholder': 'Descripción del curso'
            }),
            'students_required': forms.NumberInput(attrs={
                'class': 'block w-full px-4 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-sm',
                'placeholder': 'Cantidad de estudiantes requeridos'
            }),
            'schedule': forms.TextInput(attrs={
                'class': 'block w-full px-4 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-sm',
                'placeholder': 'Horario del curso'
            }),
            'course_image': forms.ClearableFileInput(attrs={
                'class': 'block w-full px-4 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-sm',
            }),
        }



class CursoRechazoForm(forms.Form):
    comentario = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Motivo del rechazo'}),
        label="Comentario de rechazo",
        required=True
    )
    
class CourseScheduleForm(forms.ModelForm):
    class Meta:
        model = CourseSchedule
        fields = ['day_of_week', 'start_time', 'end_time']
        widgets = {
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }