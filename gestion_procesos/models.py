from django.db import models
from django.core.exceptions import ValidationError
#from core.models import Usuario
#from gestion_organizacion.models import Secretaria, InstitutoInvestigacion, Direccion, Departamento
#from gestion_personal.models import Personal

# Create your models here.

class Proceso(models.Model):
    """Representa un proceso principal dentro del SGC (ej. Gestión de la Investigación, Gestión Académica)."""
    codigo = models.CharField(max_length=20, unique=True, verbose_name="Código del Proceso")
    nombre = models.CharField(max_length=100, verbose_name="Nombre del Proceso")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    
    # Dueño del Proceso (la persona responsable de su gestión y mejora)
    # Se vincula directamente con el modelo Personal.
    responsable_proceso = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='procesos_responsable',
        verbose_name="Responsable del Proceso"
    )
    
    secretaria_responsable = models.ForeignKey(
        'gestion_organizacion.Secretaria',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='procesos_a_cargo',
        verbose_name="Secretaría Responsable"
    )
    instituto_responsable = models.ForeignKey(
        'gestion_organizacion.InstitutoInvestigacion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='procesos_a_cargo',
        verbose_name="Instituto Responsable"
    )
    direccion_responsable = models.ForeignKey(
        'gestion_organizacion.Direccion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='procesos_a_cargo',
        verbose_name="Área Responsable"
    )
    departamento_responsable = models.ForeignKey(
        'gestion_organizacion.Departamento',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='procesos_a_cargo',
        verbose_name="Área Responsable"
    )
    
    fecha_creacion = models.DateField(auto_now_add=True, verbose_name="Fecha de Creación del Registro")
    ultima_actualizacion = models.DateTimeField(auto_now=True, verbose_name="Última Actualización del Registro")


    class Meta:
        verbose_name = "Proceso"
        verbose_name_plural = "Procesos"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"
    
    def clean(self):
        super().clean()
        # [INICIO VALIDACIÓN]
        # Asegurarse de que el proceso esté asignado a UNA y solo UNA unidad organizativa responsable.
        assigned_units = [
            self.secretaria_responsable,
            self.direccion_responsable,
            self.departamento_responsable,
            self.instituto_responsable
        ]
        assigned_count = sum(1 for unit in assigned_units if unit is not None)

        if assigned_count > 1:
            raise ValidationError("Un Proceso solo puede estar asignado a una única unidad organizativa responsable (Secretaría, Dirección, Departamento o Instituto).")
        if assigned_count == 0:
            raise ValidationError("Un Proceso debe estar asignado al menos a una unidad organizativa responsable.")
        # [FIN VALIDACIÓN]


class SubProceso(models.Model):
    """Representa un subproceso dentro de un Proceso principal."""
    proceso_padre = models.ForeignKey(Proceso, on_delete=models.CASCADE, related_name='subprocesos', verbose_name="Proceso Padre")
    codigo = models.CharField(max_length=20, verbose_name="Código del Subproceso")
    nombre = models.CharField(max_length=100, verbose_name="Nombre del Subproceso")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")

    class Meta:
        unique_together = ('proceso_padre', 'nombre') # Un código de subproceso es único dentro de su proceso padre
        verbose_name = "Subproceso"
        verbose_name_plural = "Subprocesos"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.proceso_padre.codigo}-{self.codigo} - {self.nombre}"

class Funcion(models.Model):
    """Representa una función o actividad específica dentro de un Subproceso."""
    subproceso_padre = models.ForeignKey(SubProceso, on_delete=models.CASCADE, related_name='funciones', verbose_name="Subproceso Padre")
    nombre = models.CharField(max_length=150, verbose_name="Nombre de la Función")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    responsable_funcion = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='funciones_asignadas',
        verbose_name="Responsable de la Función"
    )

    class Meta:
        verbose_name = "Función"
        verbose_name_plural = "Funciones"
        unique_together = ('subproceso_padre', 'nombre') # Un nombre de función debe ser único dentro de un subproceso
        ordering = ['nombre']

    def __str__(self):
        return f"{self.subproceso_padre.nombre} - {self.nombre}"