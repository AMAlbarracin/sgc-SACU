# gestion_calidad_core/models.py
from django.db import models
#from core.models import Usuario
#from gestion_procesos.models import Proceso, SubProceso, Funcion
#from gestion_organizacion.models import Departamento, Direccion, Secretaria, InstitutoInvestigacion
#from gestion_documental.models import Documento # Para vincular a evidencia, si se desea

class NoConformidad(models.Model):
    """Registro de una No Conformidad."""
    ESTADO_NC_CHOICES = (
        ('ABIERTA', 'Abierta'),
        ('EN_ANALISIS', 'En Análisis'),
        ('EN_TRATAMIENTO', 'En Tratamiento'),
        ('CERRADA', 'Cerrada'),
        ('VERIFICADA', 'Verificada'), # Después del tratamiento
    )
    TIPO_NC_CHOICES = (
        ('MAYOR', 'Mayor'),
        ('MENOR', 'Menor'),
        ('OBSERVACION', 'Observación'),
    )
    codigo = models.CharField(max_length=50, unique=True, verbose_name="Código de la No Conformidad")
    descripcion = models.TextField(verbose_name="Descripción de la No Conformidad")
    fecha_deteccion = models.DateField(verbose_name="Fecha de Detección")
    detectado_por = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        related_name='nc_detectadas',
        verbose_name="Detectado por"
    )
    proceso_afectado = models.ForeignKey(
        'gestion_procesos.Proceso',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='nc_afectando_proceso',
        verbose_name="Proceso Afectado"
    )
    subproceso_afectado = models.ForeignKey(
        'gestion_procesos.SubProceso',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='nc_afectando_subproceso',
        verbose_name="Subproceso Afectado"
    )
    funcion_afectada = models.ForeignKey(
        'gestion_procesos.Funcion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='nc_afectando_funcion',
        verbose_name="Función Afectada"
    )
    direccion_origen = models.ForeignKey(
        'gestion_organizacion.Direccion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='nc_origen',
        verbose_name="Área de Origen"
    )
    departamento_origen = models.ForeignKey(
        'gestion_organizacion.Departamento',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='nc_origen',
        verbose_name="Área de Origen"
    )
    secretaria_origen = models.ForeignKey(
        'gestion_organizacion.Secretaria',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='nc_origen',
        verbose_name="Secretaría de Origen"
    )
    instituto_origen = models.ForeignKey(
        'gestion_organizacion.InstitutoInvestigacion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='nc_origen',
        verbose_name="Instituto de Origen"
    )
    estado = models.CharField(max_length=20, choices=ESTADO_NC_CHOICES, default='ABIERTA', verbose_name="Estado de la No Conformidad")
    tipo_nc = models.CharField(max_length=20, choices=TIPO_NC_CHOICES, default='MENOR', verbose_name="Tipo de No Conformidad")
    fecha_cierre = models.DateField(null=True, blank=True, verbose_name="Fecha de Cierre")
    responsable_cierre = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='nc_cerradas',
        verbose_name="Responsable de Cierre"
    )
    documento_evidencia = models.ManyToManyField(
        'gestion_documental.Documento',
        blank=True,
        related_name='nc_asociadas',
        verbose_name="Documentos de Evidencia"
    )

    class Meta:
        verbose_name = "No Conformidad"
        verbose_name_plural = "No Conformidades"
        ordering = ['-fecha_deteccion']

    def __str__(self):
        return f"NC-{self.codigo} - {self.descripcion[:50]}..."

class AccionCorrectivaPreventiva(models.Model):
    """Registro de una Acción Correctiva o Preventiva."""
    TIPO_ACCION_CHOICES = (
        ('CORRECTIVA', 'Correctiva'),
        ('PREVENTIVA', 'Preventiva'),
    )
    ESTADO_ACCION_CHOICES = (
        ('ABIERTA', 'Abierta'),
        ('EN_EJECUCION', 'En Ejecución'),
        ('CERRADA', 'Cerrada'),
        ('VERIFICADA', 'Verificada'),
    )
    codigo = models.CharField(max_length=50, unique=True, verbose_name="Código de la Acción")
    no_conformidad = models.ForeignKey(
        NoConformidad,
        on_delete=models.CASCADE,
        null=True, # Puede ser una acción preventiva sin NC
        blank=True,
        related_name='acciones',
        verbose_name="No Conformidad Asociada"
    )
    tipo_accion = models.CharField(max_length=20, choices=TIPO_ACCION_CHOICES, verbose_name="Tipo de Acción")
    descripcion_problema = models.TextField(verbose_name="Descripción del Problema/Oportunidad")
    causa_raiz = models.TextField(blank=True, null=True, verbose_name="Análisis de Causa Raíz")
    accion_propuesta = models.TextField(verbose_name="Acción Propuesta")
    responsable_ejecucion = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        related_name='acciones_asignadas',
        verbose_name="Responsable de Ejecución"
    )
    fecha_planificada_inicio = models.DateField(verbose_name="Fecha Planificada de Inicio")
    fecha_planificada_fin = models.DateField(verbose_name="Fecha Planificada de Fin")
    fecha_real_inicio = models.DateField(null=True, blank=True, verbose_name="Fecha Real de Inicio")
    fecha_real_fin = models.DateField(null=True, blank=True, verbose_name="Fecha Real de Fin")
    estado = models.CharField(max_length=20, choices=ESTADO_ACCION_CHOICES, default='ABIERTA', verbose_name="Estado de la Acción")
    resultados = models.TextField(blank=True, null=True, verbose_name="Resultados Obtenidos")
    eficacia_verificada = models.BooleanField(default=False, verbose_name="Eficacia Verificada")
    fecha_verificacion_eficacia = models.DateField(null=True, blank=True, verbose_name="Fecha Verificación Eficacia")
    verificado_por = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='acciones_verificadas',
        verbose_name="Verificado por"
    )
    documento_evidencia = models.ManyToManyField(
        'gestion_documental.Documento',
        blank=True,
        related_name='acciones_asociadas',
        verbose_name="Documentos de Evidencia"
    )

    class Meta:
        verbose_name = "Acción Correctiva o Preventiva"
        verbose_name_plural = "Acciones Correctivas y Preventivas"
        ordering = ['-fecha_planificada_fin']

    def __str__(self):
        return f"{self.tipo_accion}-{self.codigo} - {self.accion_propuesta[:50]}..."

class ProgramaAuditoria(models.Model):
    """Define un programa anual o plurianual de auditorías."""
    anio = models.IntegerField(unique=True, verbose_name="Año del Programa")
    objetivo = models.TextField(verbose_name="Objetivo del Programa")
    alcance = models.TextField(verbose_name="Alcance del Programa")
    fecha_creacion = models.DateField(auto_now_add=True, verbose_name="Fecha de Creación")
    creado_por = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        related_name='programas_auditoria_creados',
        verbose_name="Creado por"
    )

    class Meta:
        verbose_name = "Programa de Auditoría"
        verbose_name_plural = "Programas de Auditoría"

    def __str__(self):
        return f"Programa de Auditoría {self.anio}"

class Auditoria(models.Model):
    """Representa una auditoría individual dentro de un programa."""
    TIPO_AUDITORIA_CHOICES = (
        ('INTERNA', 'Interna'),
        ('EXTERNA', 'Externa'),
    )
    ESTADO_AUDITORIA_CHOICES = (
        ('PLANIFICADA', 'Planificada'),
        ('EN_EJECUCION', 'En Ejecución'),
        ('FINALIZADA', 'Finalizada'),
        ('CANCELADA', 'Cancelada'),
    )
    programa_auditoria = models.ForeignKey(
        ProgramaAuditoria,
        on_delete=models.CASCADE,
        related_name='auditorias',
        verbose_name="Programa de Auditoría"
    )
    codigo = models.CharField(max_length=50, unique=True, verbose_name="Código de Auditoría")
    tipo_auditoria = models.CharField(max_length=20, choices=TIPO_AUDITORIA_CHOICES, verbose_name="Tipo de Auditoría")
    objetivo = models.TextField(verbose_name="Objetivo de la Auditoría")
    alcance = models.TextField(verbose_name="Alcance de la Auditoría")
    fecha_planificada_inicio = models.DateField(verbose_name="Fecha Planificada de Inicio")
    fecha_planificada_fin = models.DateField(verbose_name="Fecha Planificada de Fin")
    fecha_real_inicio = models.DateField(null=True, blank=True, verbose_name="Fecha Real de Inicio")
    fecha_real_fin = models.DateField(null=True, blank=True, verbose_name="Fecha Real de Fin")
    auditor_lider = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        related_name='auditorias_lideradas',
        verbose_name="Auditor Líder"
    )
    equipo_auditor = models.ManyToManyField(
        'gestion_personal.Personal',
        blank=True,
        related_name='auditorias_participadas',
        verbose_name="Equipo Auditor"
    )
    procesos_auditados = models.ManyToManyField(
        'gestion_procesos.Proceso',
        blank=True,
        related_name='auditorias_afectadas',
        verbose_name="Procesos Auditados"
    )
    estado = models.CharField(max_length=20, choices=ESTADO_AUDITORIA_CHOICES, default='PLANIFICADA', verbose_name="Estado de la Auditoría")
    informe_auditoria = models.ForeignKey(
        'gestion_documental.Documento',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='auditoria_asociada',
        verbose_name="Informe de Auditoría"
    )

    class Meta:
        verbose_name = "Auditoría"
        verbose_name_plural = "Auditorías"
        ordering = ['-fecha_planificada_inicio']

    def __str__(self):
        return f"Auditoría {self.codigo} ({self.tipo_auditoria})"

class HallazgoAuditoria(models.Model):
    """Detalle de un hallazgo (no conformidad, observación, fortaleza) de una auditoría."""
    TIPO_HALLAZGO_CHOICES = (
        ('NO_CONFORMIDAD', 'No Conformidad'),
        ('OBSERVACION', 'Observación'),
        ('FORTALEZA', 'Fortaleza'),
    )
    auditoria = models.ForeignKey(
        Auditoria,
        on_delete=models.CASCADE,
        related_name='hallazgos',
        verbose_name="Auditoría"
    )
    codigo = models.CharField(max_length=50, unique=True, verbose_name="Código del Hallazgo")
    tipo_hallazgo = models.CharField(max_length=20, choices=TIPO_HALLAZGO_CHOICES, verbose_name="Tipo de Hallazgo")
    descripcion = models.TextField(verbose_name="Descripción del Hallazgo")
    requisito_referencia = models.CharField(max_length=255, blank=True, null=True, verbose_name="Requisito de Referencia (Norma/Procedimiento)")
    evidencia_objetiva = models.TextField(blank=True, null=True, verbose_name="Evidencia Objetiva")
    fecha_deteccion = models.DateField(auto_now_add=True, verbose_name="Fecha de Detección")
    responsable_secretaria = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='hallazgos_responsable',
        verbose_name="Responsable de la Secretaria Afectada"
    )
    accion_correctiva_preventiva = models.ForeignKey(
        AccionCorrectivaPreventiva,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='hallazgo_origen',
        verbose_name="Acción Derivada (AC/AP)"
    ) # Se vincula si se genera una AC/AP a partir de este hallazgo

    class Meta:
        verbose_name = "Hallazgo de Auditoría"
        verbose_name_plural = "Hallazgos de Auditoría"
        ordering = ['-fecha_deteccion']

    def __str__(self):
        return f"Hallazgo {self.codigo} ({self.tipo_hallazgo}) de {self.auditoria.codigo}"

class RiesgoOportunidad(models.Model):
    """Gestión de riesgos y oportunidades del SGC."""
    TIPO_CONTEXTO_CHOICES = (
        ('INTERNO', 'Interno'),
        ('EXTERNO', 'Externo'),
    )
    TIPO_IMPACTO_CHOICES = (
        ('NEGATIVO', 'Riesgo (Impacto Negativo)'),
        ('POSITIVO', 'Oportunidad (Impacto Positivo)'),
    )
    SEVERIDAD_CHOICES = (
        ('BAJA', 'Baja'),
        ('MEDIA', 'Media'),
        ('ALTA', 'Alta'),
    )
    PROBABILIDAD_CHOICES = (
        ('BAJA', 'Baja'),
        ('MEDIA', 'Media'),
        ('ALTA', 'Alta'),
    )
    codigo = models.CharField(max_length=50, unique=True, verbose_name="Código de Riesgo/Oportunidad")
    descripcion = models.TextField(verbose_name="Descripción del Riesgo/Oportunidad")
    tipo_contexto = models.CharField(max_length=20, choices=TIPO_CONTEXTO_CHOICES, verbose_name="Tipo de Contexto")
    tipo_impacto = models.CharField(max_length=20, choices=TIPO_IMPACTO_CHOICES, verbose_name="Tipo de Impacto")
    fecha_identificacion = models.DateField(auto_now_add=True, verbose_name="Fecha de Identificación")
    identificado_por = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        related_name='riesgos_identificados',
        verbose_name="Identificado por"
    )
    proceso_asociado = models.ForeignKey(
        'gestion_procesos.Proceso',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='riesgos_oportunidades',
        verbose_name="Proceso Asociado"
    )
    secretaria_responsable = models.ForeignKey(
        'gestion_organizacion.Secretaria',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='riesgos_oportunidades',
        verbose_name="Área Responsable"
    )
    impacto_potencial = models.TextField(blank=True, null=True, verbose_name="Impacto Potencial")
    severidad_inicial = models.CharField(max_length=10, choices=SEVERIDAD_CHOICES, verbose_name="Severidad Inicial")
    probabilidad_inicial = models.CharField(max_length=10, choices=PROBABILIDAD_CHOICES, verbose_name="Probabilidad Inicial")
    estrategia_tratamiento = models.TextField(blank=True, null=True, verbose_name="Estrategia de Tratamiento")
    accion_tratamiento = models.ForeignKey(
        AccionCorrectivaPreventiva,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='riesgo_oportunidad_tratada',
        verbose_name="Acción de Tratamiento (AC/AP)"
    ) # Vincula a la acción generada para tratar el riesgo/oportunidad
    severidad_residual = models.CharField(max_length=10, choices=SEVERIDAD_CHOICES, null=True, blank=True, verbose_name="Severidad Residual")
    probabilidad_residual = models.CharField(max_length=10, choices=PROBABILIDAD_CHOICES, null=True, blank=True, verbose_name="Probabilidad Residual")
    fecha_cierre = models.DateField(null=True, blank=True, verbose_name="Fecha de Cierre")

    class Meta:
        verbose_name = "Riesgo u Oportunidad"
        verbose_name_plural = "Riesgos y Oportunidades"
        ordering = ['fecha_identificacion']

    def __str__(self):
        return f"RO-{self.codigo} - {self.descripcion[:50]}..."
    
    