# backend/core/views.py

from django.http import HttpResponse

def bienvenida(request):
    """Vista que responde al root path (/) con un mensaje."""
    html = "<h1>¡Bienvenido a la página de Matricula!</h1>"
    html += "<p>El API está disponible en: <a href='/api/'>/api/</a></p>"
    html += "<p>El panel de administración está disponible en: <a href='/admin/'>/admin/</a></p>"
    return HttpResponse(html)