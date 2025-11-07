from django.db import models 
from django.contrib.auth.models import AbstractUser, Group, Permission

# Create your models here.

class Usuario(AbstractUser):
    """
    Modelo de Usuario personalizado extendiendo AbstractUser de Django.
    Permite añadir campos específicos de la facultad.
    """
    ROL_SISTEMA_CHOICES = (
        ('ADMINISTRADOR', 'Administrador del Sistema'),
        ('GESTOR_PERSONAL', 'Gestor de Personal'), # Un rol para quien administra personal
        ('AUDITOR', 'Auditor de Calidad'),
        ('INVITADO', 'Invitado'),
        ('USUARIO_GRAL', 'Usuario General'), # Cualquier usuario logueado sin un rol específico
    )
    
    tipo_usuario = models.CharField(
        max_length=20,
        choices=ROL_SISTEMA_CHOICES,
        default='USUARIO_GRAL',
        verbose_name="Rol en el Sistema"
    )
    
    # Es CRUCIAL redefinir groups y user_permissions para AbstractUser si lo personalizas,
    # usando related_name únicos para evitar conflictos.
    groups = models.ManyToManyField(
        Group,
        verbose_name=('groups'),
        blank=True,
        help_text=(
            'The groups this user belongs to. A user will get all permissions '
            'granted to each of their groups.'
        ),
        related_name="custom_user_groups",
        related_query_name="user",
    )
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name=('user permissions'),
        blank=True,
        help_text=('Specific permissions for this user.'),
        related_name="custom_user_permissions",
        related_query_name="user",
    )

    class Meta:
        verbose_name = "Usuario SGC-FI"
        verbose_name_plural = "Usuarios SGC-FI"

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.username})" if self.first_name and self.last_name else self.username
    @property
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}" if self.first_name or self.last_name else self.username


