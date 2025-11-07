from django.db import models
#from core.models import Usuario
#from gestion_organizacion.models import Secretaria, InstitutoInvestigacion, Direccion, Departamento
#from gestion_procesos.models import Proceso, SubProceso, Funcion
import uuid
from django.utils import timezone
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
# Create your models here.

class TipoDocumento(models.Model):
    """Clasificación de los documentos (ej. Manual, Procedimiento, Instructivo, Registro)."""
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre del Tipo de Documento")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")

    class Meta:
        verbose_name = "Tipo de Documento"
        verbose_name_plural = "Tipos de Documento"

    def __str__(self):
        return self.nombre

class Documento(models.Model):
    """Representa un documento controlado del SGC."""
    ESTADO_DOCUMENTO_CHOICES = (
        ('BORRADOR', 'Borrador'),
        ('REVISION', 'En Revisión'),
        ('APROBADO', 'Aprobado'),
        ('OBSOLETO', 'Obsoleto'),
    )
    codigo = models.CharField(max_length=50, unique=True, verbose_name="Código del Documento")
    titulo = models.CharField(max_length=255, verbose_name="Título")
    tipo_documento = models.ForeignKey(
        TipoDocumento,
        on_delete=models.PROTECT, # No se elimina el tipo si hay documentos asociados
        related_name='documentos',
        verbose_name="Tipo de Documento"
    )
    version = models.CharField(max_length=10, default='1.0', verbose_name="Versión")
    fecha_creacion = models.DateField(auto_now_add=True, verbose_name="Fecha de Creación")
    fecha_ultima_revision = models.DateField(null=True, blank=True, verbose_name="Fecha Última Revisión")
    fecha_aprobacion = models.DateField(null=True, blank=True, verbose_name="Fecha de Aprobación")
    creado_por = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        related_name='documentos_creados',
        verbose_name="Creado por"
    )
    aprobado_por = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documentos_aprobados',
        verbose_name="Aprobado por"
    )
    contenido = models.FileField(upload_to='documentos_sgc/', verbose_name="Archivo del Documento") # Para archivos PDF, DOCX, etc.
    estado = models.CharField(max_length=20, choices=ESTADO_DOCUMENTO_CHOICES, default='BORRADOR', verbose_name="Estado")
    proceso_asociado = models.ForeignKey(
        'gestion_procesos.Proceso',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documentos',
        verbose_name="Proceso Asociado"
    )
    subproceso_asociado = models.ForeignKey(
        'gestion_procesos.SubProceso',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documentos',
        verbose_name="Subproceso Asociado"
    )
    funcion_asociada = models.ForeignKey(
        'gestion_procesos.Funcion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documentos',
        verbose_name="Función Asociada"
    )
    secretaria_responsable = models.ForeignKey(
        'gestion_organizacion.Secretaria',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documentos_a_cargo',
        verbose_name="Secretaría Responsable"
    )
    instituto_responsable = models.ForeignKey(
        'gestion_organizacion.InstitutoInvestigacion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documentos_a_cargo',
        verbose_name="Instituto Responsable"
    )
    direccion_responsable = models.ForeignKey(
        'gestion_organizacion.Direccion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documentos_a_cargo',
        verbose_name="Direccion Responsable"
    )
    departamento_responsable = models.ForeignKey(
        'gestion_organizacion.Departamento',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documentos_a_cargo',
        verbose_name="Departamento Responsable"
    )

    class Meta:
        verbose_name = "Documento"
        verbose_name_plural = "Documentos"

    def __str__(self):
        return f"{self.codigo} - {self.titulo} (v{self.version})"

class HistorialDocumento(models.Model):
    """Registra los cambios de versión y estado de un Documento."""
    documento = models.ForeignKey(
        Documento,
        on_delete=models.CASCADE,
        related_name='historial',
        verbose_name="Documento"
    )
    version_anterior = models.CharField(max_length=10, verbose_name="Versión Anterior")
    version_nueva = models.CharField(max_length=10, verbose_name="Nueva Versión")
    estado_anterior = models.CharField(max_length=20, null=True, blank=True, verbose_name="Estado Anterior")
    estado_nuevo = models.CharField(max_length=20, verbose_name="Nuevo Estado")
    fecha_cambio = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Cambio")
    realizado_por = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Realizado por"
    )
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")

    class Meta:
        verbose_name = "Historial del Documento"
        verbose_name_plural = "Historial de Documentos"
        ordering = ['-fecha_cambio'] # Ordenar por fecha de cambio descendente

    def __str__(self):
        return f"Historial de {self.documento.codigo} - V{self.version_anterior} a V{self.version_nueva}"
    
class ArchivoAdjunto(models.Model):
    """
    Modelo genérico para adjuntar archivos a cualquier otro objeto del sistema.
    """
    # El archivo en sí. 'upload_to' define el subdirectorio donde se guardará.
    archivo = models.FileField(upload_to='adjuntos/%Y/%m/%d/')
    
    # Un título o descripción corta para que el usuario pueda identificarlo.
    titulo = models.CharField(max_length=255, verbose_name="Título/Descripción")
    
    # Campos que permiten la relación genérica
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # Campo para la fecha de subida. `auto_now_add=True` lo llena automáticamente.
    fecha_subida = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Subida")
    temp_file_id = models.UUIDField(default=uuid.uuid4, null=True, blank=True)
    
    class Meta:
        verbose_name = "Archivo Adjunto"
        verbose_name_plural = "Archivos Adjuntos"
        ordering = ['-fecha_subida']

    def __str__(self):
        return f"{self.titulo} ({self.content_object})"


