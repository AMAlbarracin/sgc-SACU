# gestion_investigacion/models.py
from django.db import models
#from core.models import Usuario # Para directores, investigadores, evaluadores
#from gestion_organizacion.models import InstitutoInvestigacion, Departamento, Direccion, Secretaria # Para el instituto responsable
#from gestion_procesos.models import Proceso, SubProceso # Para asociar a procesos de investigación
#from gestion_documental.models import Documento
#from gestion_personal.models import Personal
from django.core.exceptions import ValidationError

class TipoProyectoInvestigacion(models.Model):
    """Clasificación de los tipos de proyectos de investigación (ej. PIT, PIUNT, Proyectos de Cátedra)."""
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre del Tipo de Proyecto")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")

    class Meta:
        verbose_name = "Tipo de Proyecto de Investigación"
        verbose_name_plural = "Tipos de Proyecto de Investigación"

    def __str__(self):
        return self.nombre

class ProyectoInvestigacion(models.Model):
    """Representa un proyecto de investigación en la facultad."""
    ESTADO_PROYECTO_CHOICES = (
        ('PROPUESTA', 'Propuesta'),
        ('EN_EVALUACION', 'En Evaluación'),
        ('APROBADO', 'Aprobado'),
        ('EN_EJECUCION', 'En Ejecución'),
        ('FINALIZADO', 'Finalizado'),
        ('ARCHIVADO', 'Archivado'),
        ('RECHAZADO', 'Rechazado'),
    )
    titulo = models.CharField(max_length=500, verbose_name="Título del Proyecto")
    codigo = models.CharField(max_length=100, unique=True, help_text="Código único del proyecto", verbose_name="Código")
    fecha_inicio= models.DateField(verbose_name="Fecha de Inicio")
    fecha_fin_estimada = models.DateField(blank=True, null=True, verbose_name="Fecha de finalizacion")
    tipo = models.ForeignKey(
        TipoProyectoInvestigacion,
        on_delete=models.PROTECT,
        related_name='proyectos',
        verbose_name="Tipo de Proyecto"
    )
    #Donde se adscribe el proyecto
    instituto_adscripcion = models.ForeignKey(
        'gestion_organizacion.InstitutoInvestigacion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='proyectos_asociados',
        verbose_name="Instituto de Adscripción"
    )
    departamento_adscripcion = models.ForeignKey(
        'gestion_organizacion.Departamento',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='proyectos_asociados',
        verbose_name="Departamento de Adscripción"
    )
    direccion_adscripcion = models.ForeignKey(
        'gestion_organizacion.Direccion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='proyectos_asociados',
        verbose_name="Direccion de Adscripción"
    )
    # Puedes añadir un validador 'clean' aquí para asegurar que solo se elija uno de los dos.
    
    # Integrantes del proyecto Este es el ManyToManyField que referenciara a Personal
    integrantes = models.ManyToManyField(
        'gestion_personal.Personal',
        through='ProyectoIntegrante', # Usamos un modelo intermedio para la dedicación
        related_name='proyectos_integrados',
        verbose_name="Integrantes del Proyecto"
    )
    
    director = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        related_name='proyectos_dirigidos',
        verbose_name="Director"
    )
    investigadores = models.ManyToManyField(
        'gestion_personal.Personal',
        related_name='proyectos_participados',
        blank=True,
        verbose_name="Investigadores Participantes"
    )
    instituto_responsable = models.ForeignKey(
        'gestion_organizacion.InstitutoInvestigacion',
        on_delete=models.CASCADE,
        related_name='proyectos_investigacion',
        verbose_name="Instituto Responsable"
    )
    # Resolución de aprobación del proyecto
    resolucion_aprobacion = models.ForeignKey(
        'gestion_documental.Documento',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resoluciones_proyectos',
        verbose_name="Resolución de Aprobación (PDF)"
    )
    
    fecha_inicio_prevista = models.DateField(verbose_name="Fecha de Inicio Prevista")
    fecha_fin_prevista = models.DateField(verbose_name="Fecha de Fin Prevista")
    fecha_inicio_real = models.DateField(null=True, blank=True, verbose_name="Fecha de Inicio Real")
    fecha_fin_real = models.DateField(null=True, blank=True, verbose_name="Fecha de Fin Real")
    presupuesto_asignado = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="Presupuesto Asignado")
    estado = models.CharField(max_length=20, choices=ESTADO_PROYECTO_CHOICES, default='PROPUESTA', verbose_name="Estado del Proyecto")
    resumen = models.TextField(blank=True, null=True, verbose_name="Resumen")
    objetivos = models.TextField(blank=True, null=True, verbose_name="Objetivos")
    metodologia = models.TextField(blank=True, null=True, verbose_name="Metodología")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación del Registro")
    ultima_actualizacion = models.DateTimeField(auto_now=True, verbose_name="Última Actualización del Registro")
    proceso_asociado = models.ForeignKey(
        'gestion_procesos.Proceso',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='proyectos_investigacion_sgc',
        verbose_name="Proceso SGC Asociado"
    )

    class Meta:
        verbose_name = "Proyecto de Investigación"
        verbose_name_plural = "Proyectos de Investigación"
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f"{self.codigo} - {self.titulo}"
    
    def clean(self):
        super().clean()
        if self.instituto_adscripcion and self.departamento_adscripcion:
            raise ValidationError("Un proyecto no puede estar adscrito simultáneamente a un Instituto y a un Departamento.")
        if not self.instituto_adscripcion and not self.departamento_adscripcion:
            raise ValidationError("Un proyecto debe estar adscrito al menos a un Instituto o un Departamento.")


class CriterioEvaluacion(models.Model):
    """Define los criterios usados para evaluar proyectos de investigación."""
    nombre = models.CharField(max_length=200, verbose_name="Nombre del Criterio")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    peso = models.DecimalField(max_digits=5, decimal_places=2, help_text="Peso relativo del criterio en la evaluación (ej. 0.25 para 25%)", verbose_name="Peso")

    class Meta:
        verbose_name = "Criterio de Evaluación"
        verbose_name_plural = "Criterios de Evaluación"

    def __str__(self):
        return self.nombre

class EvaluacionProyecto(models.Model):
    """Registro de una evaluación de un Proyecto de Investigación."""
    RECOMENDACION_CHOICES = (
        ('APROBAR', 'Aprobar'),
        ('APROBAR_CON_CAMBIOS', 'Aprobar con Cambios'),
        ('RECHAZAR', 'Rechazar'),
    )
    proyecto = models.ForeignKey(
        ProyectoInvestigacion,
        on_delete=models.CASCADE,
        related_name='evaluaciones',
        verbose_name="Proyecto"
    )
    evaluador = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.PROTECT,
        related_name='evaluaciones_realizadas',
        verbose_name="Evaluador"
    )
    fecha_evaluacion = models.DateField(auto_now_add=True, verbose_name="Fecha de Evaluación")
    comentarios_generales = models.TextField(blank=True, null=True, verbose_name="Comentarios Generales")
    recomendacion = models.CharField(max_length=50, choices=RECOMENDACION_CHOICES, verbose_name="Recomendación")
    documento_evaluacion = models.FileField(upload_to='evaluaciones_proyectos/', blank=True, null=True, verbose_name="Documento de Evaluación")

    class Meta:
        verbose_name = "Evaluación de Proyecto"
        verbose_name_plural = "Evaluaciones de Proyectos"
        ordering = ['-fecha_evaluacion']

    def __str__(self):
        return f"Evaluación de {self.proyecto.codigo} por {self.evaluador.username}"

class ProyectoIntegrante(models.Model):
    """
    Modelo intermedio para la relación Many-to-Many entre ProyectoInvestigacion y Personal,
    permitiendo añadir la dedicación horaria.
    """
    proyecto = models.ForeignKey(
        ProyectoInvestigacion,
        on_delete=models.CASCADE,
        verbose_name="Proyecto de Investigación"
    )
    personal = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.CASCADE,
        verbose_name="Integrante del Proyecto"
    )
    # Campo para la dedicación horaria específica para este proyecto
    dedicacion_horas_semanal = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name="Dedicación Semanal (Horas)"
    )
    # Puedes añadir un rol dentro del proyecto (ej. Director, Co-Director, Investigador)
    ROL_PROYECTO_CHOICES = (
        ('DIRECTOR', 'Director'),
        ('CO_DIRECTOR', 'Co-Director'),
        ('INVESTIGADOR', 'Investigador'),
        ('BECARIO', 'Becario'),
        ('COLABORADOR', 'Colaborador'),
    )
    rol_en_proyecto = models.CharField(
        max_length=50,
        choices=ROL_PROYECTO_CHOICES,
        default='INVESTIGADOR',
        verbose_name="Rol en el Proyecto"
    )

    class Meta:
        unique_together = ('proyecto', 'personal') # Una persona solo puede estar una vez en un proyecto
        verbose_name = "Integrante de Proyecto"
        verbose_name_plural = "Integrantes de Proyectos"

    def __str__(self):
        return f"{self.personal.usuario.get_full_name()} en {self.proyecto.nombre}"

    # Aquí es donde se podría implementar una validación más compleja
    # que sume las horas totales de una persona en todos sus proyectos y su cargo.
    # Esto requeriría una consulta a la base de datos de todas las asignaciones activas
    # de este 'personal' y compararlas con su 'dedicacion_cargo' del DocenteDetalle, etc.
    # Es un paso avanzado a considerar después de tener la estructura básica.
    def clean(self):
        super().clean()
        # [Validación Global de Horas] (Esto es complejo y lo desarrollarías después)
        # Aquí iría la lógica para sumar todas las horas de dedicación de 'self.personal'
        # en sus múltiples asignaciones (DocenteDetalle, otros Proyectos, etc.)
        # y verificar que no exceda su capacidad máxima (ej. 40 hs si es dedicación exclusiva).
        # Este es un ejemplo conceptual, no funcional directamente sin más lógica.
        # if self.personal.dedicacion_total_activa() > self.personal.dedicacion_maxima_cargo():
        #    raise ValidationError("La dedicación total del personal excede su capacidad máxima.")


class DetalleCriterioEvaluacion(models.Model):
    """Puntuación y observaciones para un criterio específico dentro de una evaluación."""
    evaluacion = models.ForeignKey(
        EvaluacionProyecto,
        on_delete=models.CASCADE,
        related_name='detalles_criterio',
        verbose_name="Evaluación"
    )
    criterio = models.ForeignKey(
        CriterioEvaluacion,
        on_delete=models.PROTECT,
        verbose_name="Criterio"
    )
    puntuacion = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name="Puntuación")
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")

    class Meta:
        unique_together = ('evaluacion', 'criterio')
        verbose_name = "Detalle Criterio de Evaluación"
        verbose_name_plural = "Detalles de Criterio de Evaluación"

    def __str__(self):
        return f"{self.evaluacion.proyecto.codigo} - {self.criterio.nombre} ({self.puntuacion})"

class IndicadorAvance(models.Model):
    """Registro periódico del avance de un proyecto de investigación."""
    proyecto = models.ForeignKey(
        ProyectoInvestigacion,
        on_delete=models.CASCADE,
        related_name='indicadores_avance',
        verbose_name="Proyecto"
    )
    fecha_reporte = models.DateField(auto_now_add=True, verbose_name="Fecha de Reporte")
    avance_porcentaje = models.DecimalField(max_digits=5, decimal_places=2, help_text="Porcentaje de avance del proyecto", verbose_name="Avance (%)")
    comentarios = models.TextField(blank=True, null=True, verbose_name="Comentarios")
    hitos_cumplidos = models.TextField(blank=True, null=True, verbose_name="Hitos Cumplidos")
    problemas_identificados = models.TextField(blank=True, null=True, verbose_name="Problemas Identificados")
    presupuesto_ejecutado = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="Presupuesto Ejecutado")

    class Meta:
        ordering = ['-fecha_reporte']
        verbose_name = "Indicador de Avance"
        verbose_name_plural = "Indicadores de Avance"

    def __str__(self):
        return f"Avance {self.proyecto.codigo} al {self.fecha_reporte} ({self.avance_porcentaje}%)"

class TipoProduccionCientifica(models.Model):
    """Clasificación de los tipos de producción científica (ej. Artículo Científico, Patente, Tesis)."""
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre del Tipo de Producción")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")

    class Meta:
        verbose_name = "Tipo de Producción Científica"
        verbose_name_plural = "Tipos de Producción Científica"

    def __str__(self):
        return self.nombre

class ProduccionCientifica(models.Model):
    """Registro de una producción científica generada."""
    titulo = models.CharField(max_length=500, verbose_name="Título de la Producción")
    tipo_produccion = models.ForeignKey(
        TipoProduccionCientifica,
        on_delete=models.PROTECT,
        verbose_name="Tipo de Producción"
    )
    proyecto_asociado = models.ForeignKey(
        ProyectoInvestigacion,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='producciones',
        verbose_name="Proyecto Asociado"
    )
    autores = models.ManyToManyField(
        'gestion_personal.Personal',
        related_name='producciones_autoria',
        blank=True,
        verbose_name="Autores"
    )
    fecha_publicacion = models.DateField(null=True, blank=True, verbose_name="Fecha de Publicación")
    revista_conferencia = models.CharField(max_length=255, blank=True, null=True, verbose_name="Revista/Conferencia")
    doi_isbn_patente = models.CharField(max_length=100, blank=True, null=True, unique=True, verbose_name="DOI/ISBN/Nº Patente")
    url_acceso = models.URLField(blank=True, null=True, verbose_name="URL de Acceso")
    documento_adjunto = models.FileField(upload_to='producciones_cientificas/', blank=True, null=True, verbose_name="Documento Adjunto")
    impacto_resumen = models.TextField(blank=True, null=True, verbose_name="Impacto/Resumen")

    class Meta:
        verbose_name = "Producción Científica"
        verbose_name_plural = "Producciones Científicas"
        ordering = ['-fecha_publicacion']

    def __str__(self):
        return f"{self.tipo_produccion.nombre}: {self.titulo[:70]}..."

class GastoProyecto(models.Model):
    """Registro de un gasto específico dentro de un proyecto de investigación."""
    proyecto = models.ForeignKey(
        ProyectoInvestigacion,
        on_delete=models.CASCADE,
        related_name='gastos',
        verbose_name="Proyecto"
    )
    fecha_gasto = models.DateField(verbose_name="Fecha del Gasto")
    descripcion = models.CharField(max_length=255, verbose_name="Descripción del Gasto")
    monto = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Monto")
    comprobante = models.FileField(upload_to='comprobantes_gastos/', blank=True, null=True, verbose_name="Comprobante")
    registrado_por = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        related_name='gastos_registrados',
        verbose_name="Registrado por"
    )

    class Meta:
        verbose_name = "Gasto de Proyecto"
        verbose_name_plural = "Gastos de Proyecto"
        ordering = ['-fecha_gasto']

    def __str__(self):
        return f"Gasto en {self.proyecto.codigo}: {self.monto} el {self.fecha_gasto}"