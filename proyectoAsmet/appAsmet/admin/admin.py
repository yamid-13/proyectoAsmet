from django.contrib import admin
from django.utils.html import format_html
from django import forms
from appAsmet.teachers.models import Teacher, CursosTeacher
from django_ckeditor_5.widgets import CKEditor5Widget
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth import get_user_model
from django.contrib import admin


User = get_user_model()  # Obtiene el modelo de usuario activo

admin.site.register(User, UserAdmin)  # Registra el modelo User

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
    list_display = ['full_name', 'title', 'is_approved', 'created_at']
    list_filter = ['is_approved']
    actions = ['approve_teachers', 'reject_teachers']


    fieldsets = (
        (None, {
            'fields': ('user', 'full_name', 'title', 'specialization', 'bio', 'is_approved', 'is_active')
        }),
    )

    def approve_teachers(self, request, queryset):
        queryset.update(is_approved=True)
        self.message_user(request, "Docentes aprobados exitosamente.")
    approve_teachers.short_description = "Aprobar docentes seleccionados"

    def reject_teachers(self, request, queryset):
        queryset.update(is_approved=False)
        self.message_user(request, "Docentes rechazados exitosamente.")
    reject_teachers.short_description = "Rechazar docentes seleccionados"
    





