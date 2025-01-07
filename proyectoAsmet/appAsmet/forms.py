from django import forms
from django.contrib.auth.models import User

# Formulario para el inicio de sesión
class LoginForm(forms.Form):
    """
    Este formulario permite a los usuarios ingresar sus credenciales para iniciar sesión.
    Campos:
    - username: Campo de texto para el nombre de usuario.
    - password: Campo de contraseña, renderizado con un widget especializado para mayor seguridad.
    """
    username = forms.CharField()  # Campo para el nombre de usuario
    password = forms.CharField(widget=forms.PasswordInput)  # Campo para la contraseña (oculta al escribir)

# Formulario para registrar nuevos usuarios
class UserRegistrationForm(forms.ModelForm):
    """
    Formulario para registrar nuevos usuarios.
    - Basado en el modelo User de Django.
    - Incluye validación adicional para verificar que las contraseñas coincidan.
    Campos personalizados:
    - password: Campo para ingresar la contraseña (oculta al escribir).
    - password2: Campo para confirmar la contraseña.
    """
    password = forms.CharField(
        label='Password',  # Etiqueta para el campo
        widget=forms.PasswordInput  # Campo oculto al escribir (contraseña)
    )
    password2 = forms.CharField(
        label='Repeat Password',  # Etiqueta para el campo
        widget=forms.PasswordInput  # Campo oculto al escribir (confirmación de contraseña)
    )

    class Meta:
        """
        Define los campos que se incluirán en el formulario basados en el modelo User.
        Campos:
        - username: Nombre de usuario.
        - first_name: Nombre del usuario.
        - email: Correo electrónico del usuario.
        """
        model = User  # Modelo base para el formulario
        fields = ['username', 'first_name', 'email']  # Campos que se incluirán en el formulario

    def clean_password2(self):
        """
        Método de validación personalizado para asegurar que las contraseñas coincidan.
        - Extrae los datos validados del formulario.
        - Compara los valores de 'password' y 'password2'.
        - Si no coinciden, lanza una excepción de validación.
        - Si coinciden, devuelve el valor de 'password2'.
        """
        cd = self.cleaned_data  # Obtiene los datos validados del formulario
        if cd['password'] != cd['password2']:  # Compara las contraseñas
            raise forms.ValidationError('Las contraseñas no son iguales')  # Error si no coinciden
        return cd['password2']  # Retorna la contraseña confirmada si todo es válido