from django.contrib import admin
from django.utils.html import format_html
from ..models import Curso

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