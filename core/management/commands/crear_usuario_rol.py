# core/management/commands/crear_usuario_rol.py
from django.core.management.base import BaseCommand
from core.models import Usuario
from gestion_personal.models import Personal, RolPersonal

class Command(BaseCommand):
    help = 'Crear usuario con rol de sistema y rol de personal'
    
    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Nombre de usuario')
        parser.add_argument('password', type=str, help='Contraseña')
        parser.add_argument('email', type=str, help='Email')
        parser.add_argument('tipo_usuario', type=str, help='Tipo de usuario (ADMINISTRADOR, GESTOR_PERSONAL, AUDITOR, etc.)')
        parser.add_argument('--nombre', type=str, help='Nombre personal', default='')
        parser.add_argument('--apellido', type=str, help='Apellido personal', default='')
        parser.add_argument('--rol_personal', type=str, help='Rol de personal (DOCENTE, NODOCENTE, BECARIO)', default=None)
    
    def handle(self, *args, **kwargs):
        username = kwargs['username']
        password = kwargs['password']
        email = kwargs['email']
        tipo_usuario = kwargs['tipo_usuario']
        nombre = kwargs['nombre']
        apellido = kwargs['apellido']
        rol_personal = kwargs['rol_personal']
        
        # Crear usuario
        if Usuario.objects.filter(username=username).exists():
            self.stdout.write(self.style.ERROR(f'El usuario {username} ya existe'))
            return
        
        usuario = Usuario.objects.create_user(
            username=username,
            email=email,
            password=password,
            tipo_usuario=tipo_usuario,
            first_name=nombre,
            last_name=apellido
        )
        
        # Crear perfil de Personal si se especificó nombre
        if nombre and apellido:
            personal = Personal.objects.create(
                usuario=usuario,
                nombre=nombre,
                apellido=apellido,
                numero_legajo=f'TEMP-{username}'
            )
            
            # Asignar rol de personal si se especificó
            if rol_personal:
                RolPersonal.objects.create(
                    personal=personal,
                    tipo_rol=rol_personal
                )
            
            self.stdout.write(self.style.SUCCESS(
                f'Usuario {username} creado con éxito con rol {tipo_usuario} y rol personal {rol_personal}'
            ))
        else:
            self.stdout.write(self.style.SUCCESS(
                f'Usuario {username} creado con éxito con rol {tipo_usuario}'
            ))
            
            