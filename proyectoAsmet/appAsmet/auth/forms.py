from django import forms
from appAsmet.models import CustomUser

class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)

class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirm Password', widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'email', 'role']

    def clean_password2(self):
        cd = self.cleaned_data
        if cd['password'] != cd['password2']:
            raise forms.ValidationError('Las contraseñas no coinciden.')
        return cd['password2']
    
    def clean_role(self):
        role = self.cleaned_data.get('role')
        # Verifica que no se asignen roles de administrador sin la debida validación
        if role == 'admin' and not self.instance.is_superuser:
            raise forms.ValidationError('No puedes asignarte a ti mismo como administrador.')
        return role