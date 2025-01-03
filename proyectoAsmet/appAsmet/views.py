from django.shortcuts import render
from .models import Curso

def cursos_views(request):
    cursos = Curso.objects.all()
    contexto = {'cursos': cursos}
    return render(request, 'pages/cursos.html', contexto)
