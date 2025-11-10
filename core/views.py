# core/views.py
import uuid
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import transaction
from core.forms import CrearUsuarioRolForm
from core.models import Usuario
from gestion_personal.models import Personal, RolPersonal
from django.views.generic import ListView, UpdateView
from django.db.models import Q
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse
from django.core.mail import send_mail
from django.conf import settings
from django.views.generic import UpdateView
from django.urls import reverse_lazy
from django.contrib.messages.views import SuccessMessageMixin


def es_administrador(user):
    """Check if user is admin or has admin role"""
    return user.is_superuser or user.tipo_usuario == 'ADMINISTRADOR'

@login_required
@user_passes_test(es_administrador, login_url='/dashboard/')
def crear_usuario_rol(request):
    """
    Vista para crear usuario completo con perfil en un solo paso
    """
    if request.method == 'POST':
        form = CrearUsuarioRolForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    # 1. Crear usuario
                    usuario = Usuario.objects.create_user(
                        username=form.cleaned_data['username'],
                        email=form.cleaned_data['email'],
                        password=form.cleaned_data['password'],
                        first_name=form.cleaned_data['nombre'],
                        last_name=form.cleaned_data['apellido'],
                        tipo_usuario=form.cleaned_data['tipo_usuario']
                    )
                    
                    # 2. Crear perfil de Personal si se especificó
                    personal = None
                    if form.cleaned_data['nombre'] and form.cleaned_data['apellido'] and form.cleaned_data['rol_personal']:
                        # Usar username como legajo temporal (útil para el administrador)
                        legajo_base = usuario.username
                        
                        # Verificar si ya existe y añadir sufijo si es necesario
                        legajo = legajo_base
                        counter = 1
                        while Personal.objects.filter(numero_legajo=legajo).exists():
                            legajo = f"{legajo_base}-{counter}"
                            counter += 1
                        
                        # Crear perfil de personal
                        personal = Personal.objects.create(
                            usuario=usuario,
                            nombre=form.cleaned_data['nombre'],
                            apellido=form.cleaned_data['apellido'],
                            numero_legajo=legajo
                        )
                        
                        # Asignar rol de personal
                        RolPersonal.objects.create(
                            personal=personal,
                            tipo_rol=form.cleaned_data['rol_personal']
                        )
                    
                    # 3. ENVIAR EMAIL AUTOMÁTICO
                    # Obtener el rol institucional correctamente
                    rol_institucional = 'N/A'
                    if personal and personal.roles_personal.exists():
                        primer_rol = personal.roles_personal.first()
                        if primer_rol:
                            rol_institucional = primer_rol.get_tipo_rol_display()
                    
                    subject = '🎓 Bienvenido al SACU - Sistema de Gestión Universitaria'
                    message = f'''
Estimado/a {usuario.first_name} {usuario.last_name},

Se ha creado su cuenta en el Sistema de Gestión de Calidad Universitaria (SACU).

🔐 CREDENCIALES DE ACCESO:
· Usuario: {usuario.username}
· Contraseña: {form.cleaned_data['password']}
· Email: {usuario.email}

🔗 ENLACE DE ACCESO:
http://localhost:8000/accounts/login/

📋 ROLES ASIGNADOS:
· Sistema: {usuario.get_tipo_usuario_display()}
· Institucional: {rol_institucional}

Para cualquier consulta, contacte al administrador del sistema.

Saludos cordiales,
SACU - Facultad de Ingeniería - UNSJ
'''
                    
                    # Enviar email (en desarrollo se verá en consola)
                    send_mail(
                        subject,
                        message,
                        settings.DEFAULT_FROM_EMAIL,
                        [usuario.email],
                        fail_silently=False,
                    )
                
                # ✅ SWEET ALERT 2 - Mensaje de éxito
                success_message = f'''
                <script>
                    document.addEventListener('DOMContentLoaded', function() {{
                        Swal.fire({{
                            icon: 'success',
                            title: '¡Usuario Creado!',
                            html: 'Usuario <strong>{usuario.username}</strong> creado con éxito.<br>Email enviado a {usuario.email}',
                            showConfirmButton: true,
                            timer: 5000
                        }}).then(() => {{
                            window.location.href = '{reverse("listar_usuarios")}';
                        }});
                    }});
                </script>
                '''
                
                # Guardar mensaje para mostrar en la siguiente página
                messages.success(request, success_message, extra_tags='safe')
                return redirect('listar_usuarios')
                
            except Exception as e:
                # ✅ SWEET ALERT 2 - Mensaje de error
                error_message = f'''
                <script>
                    document.addEventListener('DOMContentLoaded', function() {{
                        Swal.fire({{
                            icon: 'error',
                            title: 'Error al Crear Usuario',
                            text: '{str(e)}',
                            showConfirmButton: true
                        }});
                    }});
                </script>
                '''
                messages.error(request, error_message, extra_tags='safe')
    else:
        form = CrearUsuarioRolForm()
    
    return render(request, 'core/crear_usuario_rol.html', {
        'form': form,
        'titulo': 'Crear Nuevo Usuario del Sistema'
    })
    
    
    
    
    
class ListarUsuariosView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """
    Lista todos los usuarios con búsqueda, filtros y paginación
    """
    model = Usuario
    template_name = 'core/listar_usuarios.html'
    context_object_name = 'usuarios'
    paginate_by = 20
    
    def test_func(self):
        """Solo administradores pueden ver la lista"""
        return self.request.user.is_superuser or self.request.user.tipo_usuario == 'ADMINISTRADOR'
    
    def get_queryset(self):
        """Búsqueda y filtros"""
        queryset = Usuario.objects.all().select_related('perfil_personal')
        
        # Búsqueda
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search) |
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(email__icontains=search)
            )
        
        # Filtro por rol del sistema
        rol_sistema = self.request.GET.get('rol_sistema')
        if rol_sistema:
            queryset = queryset.filter(tipo_usuario=rol_sistema)
        
        return queryset.order_by('-date_joined')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search'] = self.request.GET.get('search', '')
        context['rol_sistema'] = self.request.GET.get('rol_sistema', '')
        context['roles_sistema'] = [
            ('ADMINISTRADOR', 'Administrador'),
            ('GESTOR_PERSONAL', 'Gestor de Personal'),
            ('AUDITOR', 'Auditor'),
            ('USUARIO_GRAL', 'Usuario General'),
        ]
        return context

class EditarUsuarioCompletoView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, UpdateView):
    """
    Editar usuario completo: datos, rol sistema y rol personal
    """
    model = Usuario
    template_name = 'core/editar_usuario_completo.html'
    success_message = '✅ Usuario actualizado con éxito!'
    
    def test_func(self):
        return self.request.user.is_superuser or self.request.user.tipo_usuario == 'ADMINISTRADOR'
    
    def get_form_class(self):
        """Formulario dinámico para editar"""
        from django import forms
        
        class EditarUsuarioForm(forms.ModelForm):
            class Meta:
                model = Usuario
                fields = ['first_name', 'last_name', 'email', 'tipo_usuario', 'is_active']
                widgets = {
                    'first_name': forms.TextInput(attrs={'class': 'form-control'}),
                    'last_name': forms.TextInput(attrs={'class': 'form-control'}),
                    'email': forms.EmailInput(attrs={'class': 'form-control'}),
                    'tipo_usuario': forms.Select(attrs={'class': 'form-select'}),
                    'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'})
                }
            
            # Campo adicional para rol de personal
            rol_personal = forms.ChoiceField(
                choices=[
                    ('', '--- Sin rol de personal ---'),
                    ('DOCENTE', 'Docente'),
                    ('NODOCENTE', 'No Docente'),
                    ('BECARIO', 'Becario'),
                ],
                required=False,
                label='Rol Institucional',
                widget=forms.Select(attrs={'class': 'form-select'})
            )
            
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                # Si el usuario tiene rol personal, cargarlo
                if hasattr(self.instance, 'perfil_personal') and self.instance.perfil_personal.roles_personal.exists():
                    rol = self.instance.perfil_personal.roles_personal.first()
                    if rol:
                        self.fields['rol_personal'].initial = rol.tipo_rol
            
            def save(self, commit=True):
                usuario = super().save(commit=commit)
                
                # Actualizar rol de personal
                nuevo_rol = self.cleaned_data.get('rol_personal')
                if nuevo_rol:
                    # Si no existe perfil personal, crearlo
                    if not hasattr(usuario, 'perfil_personal'):
                        from gestion_personal.models import Personal
                        Personal.objects.create(
                            usuario=usuario,
                            nombre=usuario.first_name,
                            apellido=usuario.last_name,
                            numero_legajo=usuario.username
                        )
                    
                    # Actualizar o crear rol
                    personal = usuario.perfil_personal
                    rol, created = personal.roles_personal.get_or_create(
                        defaults={'tipo_rol': nuevo_rol}
                    )
                    if not created:
                        rol.tipo_rol = nuevo_rol
                        rol.save()
                
                return usuario
        return EditarUsuarioForm
    
    def get_success_url(self):
        return reverse_lazy('listar_usuarios')
    
    