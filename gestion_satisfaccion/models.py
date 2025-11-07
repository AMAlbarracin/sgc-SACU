# gestion_satisfaccion/models.py
from django.db import models
#from core.models import Usuario
#from gestion_calidad_core.models import AccionCorrectivaPreventiva

class ParteInteresada(models.Model):
    """Define una parte interesada relevante para la facultad (ej. Estudiantes, Docentes, Empleadores)."""
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre de la Parte Interesada")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")

    class Meta:
        verbose_name = "Parte Interesada"
        verbose_name_plural = "Partes Interesadas"

    def __str__(self):
        return self.nombre

class MecanismoFeedback(models.Model):
    """Define un mecanismo para recoger feedback (ej. Encuesta de Satisfacción, Buzón de Sugerencias)."""
    nombre = models.CharField(max_length=100, verbose_name="Nombre del Mecanismo")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    parte_interesada = models.ForeignKey(
        ParteInteresada,
        on_delete=models.CASCADE,
        related_name='mecanismos_feedback',
        verbose_name="Parte Interesada"
    )
    responsable = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        related_name='mecanismos_feedback_responsable',
        verbose_name="Responsable del Mecanismo"
    )
    fecha_creacion = models.DateField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Mecanismo de Feedback"
        verbose_name_plural = "Mecanismos de Feedback"

    def __str__(self):
        return self.nombre

class RegistroFeedback(models.Model):
    """Registra un feedback específico recibido a través de un mecanismo."""
    mecanismo_feedback = models.ForeignKey(
        MecanismoFeedback,
        on_delete=models.CASCADE,
        related_name='registros_feedback',
        verbose_name="Mecanismo de Feedback"
    )
    fecha_registro = models.DateField(auto_now_add=True, verbose_name="Fecha de Registro")
    observacion = models.TextField(verbose_name="Observación/Comentario")
    sugerencia_mejora = models.TextField(blank=True, null=True, verbose_name="Sugerencia de Mejora")
    anonimo = models.BooleanField(default=True, verbose_name="Es Anónimo?")
    registrado_por = models.ForeignKey(
        'gestion_personal.Personal',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='feedback_registrado',
        verbose_name="Registrado por"
    )
    analizado = models.BooleanField(default=False, verbose_name="Analizado")
    acciones_derivadas = models.ManyToManyField(
        'gestion_calidad_core.AccionCorrectivaPreventiva',
        blank=True,
        related_name='feedback_derivado',
        verbose_name="Acciones Derivadas (AC/AP)"
    )

    class Meta:
        verbose_name = "Registro de Feedback"
        verbose_name_plural = "Registros de Feedback"
        ordering = ['-fecha_registro']

    def __str__(self):
        return f"Feedback de {self.mecanismo_feedback.nombre} ({self.fecha_registro})"