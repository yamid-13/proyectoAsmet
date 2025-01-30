from django.contrib import admin
from django.utils.html import format_html
from ..models import Curso
from appAsmet.teachers.models import Teacher

@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'descripcion', 'duracion', 'fecha_creacion', 'mostrar_imagen')
    list_filter = ('fecha_creacion',)  # Opcional: agrega filtros
    search_fields = ('nombre', 'descripcion')  # Opcional: permite buscar en nombre y descripción

    def mostrar_imagen(self, obj):
        """
        Función para mostrar la imagen en la lista de cursos en el panel de administración.
        """
        if obj.imagen:
            return format_html('<img src="{}" width="50" height="50" style="object-fit: cover;"/>', obj.imagen.url)
        return "Sin imagen"
    mostrar_imagen.short_description = "Imagen"

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'specialization', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'specialization')  # Filtra por si está aprobado o no
    search_fields = ('full_name', 'specialization')  # Permite búsqueda por nombre o especialización