import django_filters # type: ignore
from .models import Curso, CustomUser

class CursoFilter(django_filters.FilterSet):
    nombre = django_filters.CharFilter(lookup_expr='icontains')
    duracion_min = django_filters.NumberFilter(field_name='duracion', lookup_expr='gte')
    duracion_max = django_filters.NumberFilter(field_name='duracion', lookup_expr='lte')
    fecha_creacion = django_filters.DateFromToRangeFilter()

    class Meta:
        model = Curso
        fields = ['nombre', 'duracion_min', 'duracion_max', 'fecha_creacion']

class UserFilter(django_filters.FilterSet):
    username = django_filters.CharFilter(lookup_expr='icontains')
    role = django_filters.ChoiceFilter(choices=CustomUser.ROLE_CHOICES)

    class Meta:
        model = CustomUser
        fields = ['username', 'role']