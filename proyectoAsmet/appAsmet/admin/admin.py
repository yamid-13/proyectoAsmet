from django.contrib import admin
from django.utils.html import format_html
from django import forms
from appAsmet.teachers.models import Teacher, CursosTeacher
from django_ckeditor_5.widgets import CKEditor5Widget

# Definir un formulario para usar CKEditor5
class CursosTeacherForm(forms.ModelForm):
    class Meta:
        model = CursosTeacher
        fields = '__all__'
        widgets = {
            "description": CKEditor5Widget(config_name="default"),
        }

@admin.register(CursosTeacher)
class CursoAdmin(admin.ModelAdmin):
    form = CursosTeacherForm  # Se asigna el formulario al admin
    list_display = ('name', 'mostrar_imagen', 'students_required', 'schedule')
    list_filter = ()  # Opcional: agrega filtros
    search_fields = ('name', 'description')  # Permite buscar en nombre y descripción

    def mostrar_imagen(self, obj):
        """
        Función para mostrar la imagen en la lista de cursos en el panel de administración.
        """
        if obj.course_image:
            return format_html('<img src="{}" width="50" height="50" style="object-fit: cover;"/>', obj.course_image.url)
        return "Sin imagen"
    mostrar_imagen.short_description = "Imagen"

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'specialization', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'specialization')  # Filtra por si está aprobado o no
    search_fields = ('full_name', 'specialization')  # Permite búsqueda por nombre o especialización
