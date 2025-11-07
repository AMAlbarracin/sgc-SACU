# autoevaluacion/models.py
from django.db import models
from gestion_calidad_core.models import NoConformidad

class Dimension(models.Model):
    numero = models.IntegerField(choices=[
        (1, 'Contexto Institucional'),
        (2, 'Proyecto Académico'),
        (3, 'Comunidad Universitaria'),
        (4, 'Infraestructura'),
    ], unique=True)
    
    def __str__(self):
        nombres = {
            1: "Dimensión 1: Contexto Institucional",
            2: "Dimensión 2: Proyecto Académico",
            3: "Dimensión 3: Comunidad Universitaria",
            4: "Dimensión 4: Infraestructura",
        }
        return nombres[self.numero]

class Componente(models.Model):
    codigo = models.CharField(max_length=10, unique=True)  # Ej: "1.1", "2.3"
    nombre = models.CharField(max_length=200)
    dimension = models.ForeignKey(Dimension, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"

TIPO_ARCUSUR_CHOICES = [
    ('favorable', 'Aspecto favorable'),
    ('desfavorable', 'Aspecto desfavorable'),
] 

class RegistroAutoevaluacion(models.Model):
    """Registro de aspectos ARCU-SUR que puede vincularse a una NoConformidad."""
    tipo_arcusur = models.CharField(max_length=20, choices=TIPO_ARCUSUR_CHOICES)
    componente = models.ForeignKey(Componente, on_delete=models.CASCADE)
    descripcion = models.TextField()
    acciones_mejora = models.TextField(blank=True)
    estrategia_institucional = models.TextField(blank=True)
    redmine_issue_id = models.IntegerField(null=True, blank=True)
    
    # Vinculación con gestión de calidad
    no_conformidad = models.OneToOneField(
        NoConformidad,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="No Conformidad vinculada"
    )

    class Meta:
        verbose_name = "Registro de Autoevaluación ARCU-SUR"
        verbose_name_plural = "Registros de Autoevaluación ARCU-SUR"

    def __str__(self):
        return f"{self.get_tipo_arcusur_display()} en {self.componente.codigo}"

class Evidencia(models.Model):
    registro = models.ForeignKey(RegistroAutoevaluacion, on_delete=models.CASCADE)
    archivo = models.FileField(upload_to='evidencias/')
    descripcion = models.CharField(max_length=200)
    subido_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.descripcion
    
    
    
    