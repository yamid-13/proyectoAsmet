from django import forms
from .models import TeacherPreRegistration

class TeacherPreRegistrationForm(forms.ModelForm):
    """
    Formulario para la preinscripción de docentes.
    """
    class Meta:
        model = TeacherPreRegistration
        fields = ['first_name', 'last_name', 'email', 'specialty', 'experience', 'documents']
        widgets = {
            'experience': forms.Textarea(attrs={'rows': 4}),
        }
    
    # Si quieres validaciones adicionales en los campos, puedes agregarlas aquí.
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            raise forms.ValidationError("El email es obligatorio.")
        return email