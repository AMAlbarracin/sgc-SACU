# 00-SACU-FI/SACU/views.py
from django.shortcuts import render

def home(request):
    """Vista para la página de inicio principal (carga completa de la página)."""
    # Esta vista simplemente renderiza la base.html. El contenido por defecto está en base.html
    return render(request, 'base.html', {})

def home_ajax(request):
    """Vista para cargar dinámicamente el contenido del dashboard (fragmento HTML)."""
    # Esta vista solo renderiza el contenido que va dentro del main-content
    return render(request, 'home_dashboard_content.html', {})