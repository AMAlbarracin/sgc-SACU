# core/forms.py - REEMPLAZAR TODO EL FORMULARIO
from django import forms
from django.core.exceptions import ValidationError
from core.models import Usuario
from gestion_personal.models import RolPersonal

class CrearUsuarioRolForm(forms.Form):
    """
    Formulario único para crear usuario con rol y perfil completo
    """
    # Datos de login (Usuario)
    username = forms.CharField(
        max_length=150,
        label='Nombre de Usuario',
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': 'ej: juan.perez',
            'autocomplete': 'new-username'  # ✅ Evita autocompletado
        })
    )
    
    password = forms.CharField(
        max_length=128,
        label='Contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 
            'placeholder': 'Mínimo 8 caracteres',
            'autocomplete': 'new-password'  # ✅ Evita autocompletado
        })
    )
    
    email = forms.EmailField(
        label='Correo Electrónico',
        widget=forms.EmailInput(attrs={
            'class': 'form-control', 
            'placeholder': 'ej: jperez@unsj.edu.ar'
        })
    )
    
    tipo_usuario = forms.ChoiceField(
        choices=Usuario.ROL_SISTEMA_CHOICES,
        initial='USUARIO_GRAL',
        label='Rol en el Sistema',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    # Datos personales (sin legajo)
    nombre = forms.CharField(
        max_length=100,
        label='Nombre',
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre real'})
    )
    
    apellido = forms.CharField(
        max_length=100,
        label='Apellido',
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido'})
    )
    
    # Rol de personal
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
    
    def clean_username(self):
        """Validar que el username no exista"""
        username = self.cleaned_data.get('username')
        if Usuario.objects.filter(username=username).exists():
            raise ValidationError('Este nombre de usuario ya está en uso.')
        return username
    
    def clean_password(self):
        """Validar longitud de contraseña"""
        password = self.cleaned_data.get('password')
        if len(password) < 8:
            raise ValidationError('La contraseña debe tener al menos 8 caracteres.')
        return password
    
    def clean(self):
        """Validaciones cruzadas"""
        cleaned_data = super().clean()
        
        # Si se selecciona rol personal, debe haber nombre y apellido
        rol_personal = cleaned_data.get('rol_personal')
        nombre = cleaned_data.get('nombre')
        apellido = cleaned_data.get('apellido')
        
        if rol_personal and (not nombre or not apellido):
            raise ValidationError('Debe ingresar Nombre y Apellido para asignar un rol de personal.')
        
        return cleaned_data
    