from django.shortcuts import render
from .models import Login, Registro

def login_views(request):
    users = Login.objects.all()
    contexto = {'users': users}
    return render(request, 'pages/login.html', contexto)
