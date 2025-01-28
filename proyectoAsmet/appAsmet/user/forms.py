from django import forms
from appAsmet.models import CustomUser


# Formulario para gestionar la creación y actualización de usuarios.
# Este formulario permite modificar campos como el nombre de usuario, nombre, apellido, correo electrónico,
# y los estados de 'is_staff' e 'is_active'. Se personalizan los widgets para mejorar la experiencia del usuario.
class UserForm(forms.ModelForm):
    """
    Formulario para la creación y edición de usuarios. Permite gestionar los campos principales como 
    el nombre de usuario, el nombre y apellido del usuario, su correo electrónico y el estado de su cuenta
    (activo o inactivo) y rol de staff. Este formulario se basa en el modelo 'CustomUser'.
    Los campos incluyen validaciones y personalización de los campos de entrada (widgets).
    """
    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'last_name', 'email', 'is_staff', 'is_active']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg text-gray-800 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            }),

            'first_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg text-gray-800 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            }),
            
            'last_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg text-gray-800 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            }),
           
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg text-gray-800 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            }),
           
            'is_staff': forms.CheckboxInput(attrs={
                'class': 'rounded text-blue-500 focus:ring-2 focus:ring-blue-500',
            }),
           
            'is_active': forms.CheckboxInput(attrs={
                'class': 'rounded text-blue-500 focus:ring-2 focus:ring-blue-500',
            }),
        }
