from django import forms
from appAsmet.models import CustomUser
from django.core.exceptions import ValidationError
import re

# Formulario para inicio de sesión con campos 'username' y 'password'.
class LoginForm(forms.Form):
    email = forms.EmailField(label="Correo Electrónico")
    password = forms.CharField(widget=forms.PasswordInput)
    

# Formulario para registrar nuevos usuarios, validando contraseñas y rol 'admin'.
class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirmar Contraseña', widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'email', 'role']

    def clean_password2(self):
        cd = self.cleaned_data
        password = cd.get('password')
        password2 = cd.get('password2')

        if password != password2:
            raise forms.ValidationError('Las contraseñas no coinciden.')

        # Validación de la contraseña (mínimo 8 caracteres, al menos una mayúscula, un número y un carácter especial)
        if len(password) < 8:
            raise forms.ValidationError('La contraseña debe tener al menos 8 caracteres.')
        if not re.search(r'[A-Z]', password):  # Al menos una mayúscula
            raise forms.ValidationError('La contraseña debe contener al menos una letra mayúscula.')
        if not re.search(r'[0-9]', password):  # Al menos un número
            raise forms.ValidationError('La contraseña debe contener al menos un número.')
        if not re.search(r'[@$!%*?&]', password):  # Al menos un carácter especial
            raise forms.ValidationError('La contraseña debe contener al menos un carácter especial (@, $, %, *, ?, &).')
        
        return password2

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError('Este correo electrónico ya está registrado.')
        return email

    def clean_role(self):
        role = self.cleaned_data.get('role')
        
        # Aquí podemos definir los roles permitidos si es necesario
        valid_roles = ['admin', 'student']  # Ajusta según tus roles definidos

        if role not in valid_roles:
            raise forms.ValidationError(f"El rol '{role}' no es válido. Los roles permitidos son: {', '.join(valid_roles)}.")

        # Validación para asegurarnos de que no un usuario pueda asignarse el rol de administrador si no es superusuario
        if role == 'admin' and not self.instance.is_superuser:
            raise forms.ValidationError('No puedes asignarte a ti mismo como administrador.')

        return role
