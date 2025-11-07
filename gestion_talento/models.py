# gestion_talento/models.py
from django.db import models
#from core.models import Usuario
#from gestion_organizacion.models import Direccion, Departamento, Secretaria, InstitutoInvestigacion
#from gestion_documental.models import Documento # Para certificados, etc.

class Competencia(models.Model):
    """Define una competencia requerida o desarrollada."""
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre de la Competencia")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")

    class Meta:
        verbose_name = "Competencia"
        verbose_name_plural = "Competencias"

    def __str__(self):
        return self.nombre

class PerfilCompetencia(models.Model):
    """Asocia competencias a un usuario o puesto."""
    usuario = models.OneToOneField(
        'gestion_personal.Personal',
        on_delete=models.CASCADE,
        related_name='perfil_competencia',
        verbose_name="Usuario"
    )
    competencias = models.ManyToManyField(
        Competencia,
        through='CompetenciaAdquirida', # Usa un modelo intermedio para nivel/fecha
        related_name='perfiles_usuario',
        verbose_name="Competencias Adquiridas"
    )
    puesto = models.CharField(max_length=100, blank=True, null=True, verbose_name="Puesto o Rol")
    direccion_asignada = models.ForeignKey(
        'gestion_organizacion.Direccion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='perfiles_competencia',
        verbose_name="Direccion Asignada"
    )
    departamento_asignada = models.ForeignKey(
        'gestion_organizacion.Departamento',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='perfiles_competencia',
        verbose_name="Departamento Asignada"
    )
    secretaria_asignada = models.ForeignKey(
        'gestion_organizacion.Secretaria',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='perfiles_competencia',
        verbose_name="Secretaría Asignada"
    )
    instituto_asignado = models.ForeignKey(
        'gestion_organizacion.InstitutoInvestigacion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='perfiles_competencia',
        verbose_name="Instituto Asignado"
    )
    fecha_actualizacion = models.DateField(auto_now=True, verbose_name="Fecha de Última Actualización")

    class Meta:
        verbose_name = "Perfil de Competencia"
        verbose_name_plural = "Perfiles de Competencia"

    def __str__(self):
        return f"Perfil de {self.usuario.username}"

class CompetenciaAdquirida(models.Model):
    """Modelo intermedio para la M2M entre PerfilCompetencia y Competencia, añadiendo el nivel."""
    NIVEL_COMPETENCIA_CHOICES = (
        ('BASICO', 'Básico'),
        ('INTERMEDIO', 'Intermedio'),
        ('AVANZADO', 'Avanzado'),
        ('EXPERTO', 'Experto'),
    )
    perfil = models.ForeignKey(
        PerfilCompetencia,
        on_delete=models.CASCADE,
        verbose_name="Perfil de Competencia"
    )
    competencia = models.ForeignKey(
        Competencia,
        on_delete=models.CASCADE,
        verbose_name="Competencia"
    )
    nivel = models.CharField(max_length=20, choices=NIVEL_COMPETENCIA_CHOICES, verbose_name="Nivel Adquirido")
    fecha_adquisicion = models.DateField(null=True, blank=True, verbose_name="Fecha de Adquisición")
    verificado_por = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='competencias_verificadas',
        verbose_name="Verificado por"
    )

    class Meta:
        unique_together = ('perfil', 'competencia') # Un perfil solo puede tener una instancia de una competencia
        verbose_name = "Competencia Adquirida"
        verbose_name_plural = "Competencias Adquiridas"

    def __str__(self):
        return f"{self.perfil.usuario.username} - {self.competencia.nombre} ({self.nivel})"


class Capacitacion(models.Model):
    """Registro de una capacitación realizada o planificada."""
    TIPO_CAPACITACION_CHOICES = (
        ('INTERNA', 'Interna'),
        ('EXTERNA', 'Externa'),
    )
    nombre = models.CharField(max_length=255, verbose_name="Nombre de la Capacitación")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    tipo_capacitacion = models.CharField(max_length=20, choices=TIPO_CAPACITACION_CHOICES, verbose_name="Tipo de Capacitación")
    fecha_inicio = models.DateField(verbose_name="Fecha de Inicio")
    fecha_fin = models.DateField(verbose_name="Fecha de Fin")
    organizador = models.CharField(max_length=100, blank=True, null=True, verbose_name="Organizador")
    responsable_interno = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='capacitaciones_organizadas',
        verbose_name="Responsable Interno"
    )
    participantes = models.ManyToManyField(
        'gestion_personal.Personal',
        related_name='capacitaciones_recibidas',
        blank=True,
        verbose_name="Participantes"
    )
    costo = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="Costo")
    documento_certificado = models.ManyToManyField(
        'gestion_documental.Documento',
        blank=True,
        related_name='capacitaciones_certificadas',
        verbose_name="Documentos / Certificados"
    )
    competencias_asociadas = models.ManyToManyField(
        Competencia,
        blank=True,
        related_name='capacitaciones',
        verbose_name="Competencias Asociadas"
    )

    class Meta:
        verbose_name = "Capacitación"
        verbose_name_plural = "Capacitaciones"
        ordering = ['-fecha_fin']

    def __str__(self):
        return f"{self.nombre} ({self.fecha_inicio.year})"