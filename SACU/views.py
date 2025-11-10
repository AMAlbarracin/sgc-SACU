# 00-SACU-FI/SACU/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

@login_required
def home(request):
    """
    Vista principal que redirige según TIPO DE USUARIO (sistema) y ROL DE PERSONAL (institución)
    """
    user = request.user
    
    # 1. PRIORIZAR POR TIPO DE USUARIO (del modelo Usuario)
    if user.tipo_usuario == 'ADMINISTRADOR':
        return redirect('admin_dashboard')
    
    elif user.tipo_usuario == 'AUDITOR':
        return redirect('admin_dashboard')  # Luego crear dashboard_auditor
    
    elif user.tipo_usuario == 'GESTOR_PERSONAL':
        return redirect('admin_dashboard')  # Luego dashboard_rrhh
    
    # 2. SI NO TIENE TIPO ESPECIAL, USAR ROL DE PERSONAL
    try:
        personal = user.perfil_personal
        roles = personal.roles_personal.values_list('tipo_rol', flat=True)
        
        if 'DOCENTE' in roles:
            return redirect('admin_dashboard')  # Luego dashboard_docente
        elif 'NODOCENTE' in roles:
            return redirect('admin_dashboard')  # Luego dashboard_nodocente
        
    except:
        pass
    
    # 3. USUARIO INVITADO O GENERAL
    return render(request, 'home_dashboard_content.html', {
        'mensaje': 'Usuario con acceso básico. Contacte al administrador para más permisos.'
    })
    

def home_ajax(request):
    """Vista para cargar dinámicamente el contenido del dashboard (fragmento HTML)."""
    # Esta vista solo renderiza el contenido que va dentro del main-content
    return render(request, 'home_dashboard_content.html', {})