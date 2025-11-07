# gestion_organizacion/models.py
from django.db import models
from django.core.exceptions import ValidationError
from datetime import date
from core.models import Usuario # Importamos Usuario para los responsables
#from gestion_documental.models import Documento # Para adjuntar ordenanzas y resoluciones
#from gestion_personal.models import Personal # Para el personal integrante de Institutos/Áreas


# --- Opciones de Nombres Fijos para Secretarías y Roles ---

SECRETARIA_CHOICES = (
    ('DECANATO', 'Decanato'),
    ('VICEDECANATO', 'Vicedecanato'),
    ('SEC_ADMINISTRATIVA_FINANCIERA', 'Secretaría Administrativa Financiera'),
    ('SEC_ACADEMICA', 'Secretaría Académica'),
    ('SEC_INVESTIGACION', 'Secretaría de Investigación'),
    ('SEC_EXTENSION_UNIVERSITARIA', 'Secretaría de Extensión Universitaria'),
    ('SEC_ASUNTOS_ESTUDIANTILES', 'Secretaría de Asuntos Estudiantiles'),
    ('SEC_TECNICA', 'Secretaría Técnica'),
    ('SEC_CONSEJO_DIRECTIVO', 'Secretaría del Consejo Directivo'),
    ('CONSEJO_DIRECTIVO', 'Consejo Directivo'),
)

# --- Modelos de Unidades Organizativas del Organigrama ---

class Secretaria(models.Model):
    """
    Representa una Secretaría o un Órgano de alto nivel como Decanato/Vicedecanato.
    """
    nombre = models.CharField(max_length=100, choices=SECRETARIA_CHOICES, unique=True, verbose_name="Nombre de la Secretaría")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    fecha_creacion_registro = models.DateField(auto_now_add=True, verbose_name="Fecha de Creación del Registro")
    ultima_actualizacion_registro = models.DateTimeField(auto_now=True, verbose_name="Última Actualización del Registro")

    class Meta:
        verbose_name = "Secretaría / Órgano Superior"
        verbose_name_plural = "Secretarías / Órganos Superiores"

    def __str__(self):
        return self.get_nombre_display()


class Direccion(models.Model):
    """
    Representa una Dirección dentro de una Secretaría (ej. Dir. Administrativa, Dir. Personal).
    """
    nombre = models.CharField(max_length=150, unique=True, verbose_name="Nombre de la Dirección")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    secretaria_superior = models.ForeignKey(
        Secretaria,
        on_delete=models.CASCADE,
        related_name='direcciones',
        verbose_name="Secretaría a la que pertenece"
    )
    fecha_creacion_registro = models.DateField(auto_now_add=True, verbose_name="Fecha de Creación del Registro")
    ultima_actualizacion_registro = models.DateTimeField(auto_now=True, verbose_name="Última Actualización del Registro")

    # Personal integrante de la Dirección
    personal_integrante = models.ManyToManyField(
        'gestion_personal.Personal',
        blank=True,
        related_name='direcciones_integradas',
        verbose_name="Personal Integrante"
    )

    class Meta:
        verbose_name = "Dirección"
        verbose_name_plural = "Direcciones"

    def __str__(self):
        return self.nombre


class Departamento(models.Model):
    """
    Representa un Departamento de Carrera o Área específica, dependiente de una Dirección
    o directamente de una Secretaría (ej. Ing. Civil, Ing. Eléctrica).
    """
    nombre = models.CharField(max_length=150, unique=True, verbose_name="Nombre del Departamento / Carrera")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    # Puede depender de una Dirección O de una Secretaría (ej. Secretaría Académica)
    direccion_superior = models.ForeignKey(
        Direccion,
        on_delete=models.SET_NULL, # Si se elimina la Dirección, el Departamento puede quedar sin superior
        null=True,
        blank=True,
        related_name='departamentos',
        verbose_name="Dirección a la que pertenece (opcional)"
    )
    secretaria_superior = models.ForeignKey( # Para departamentos que dependen directamente de una Secretaría
        Secretaria,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='departamentos_directos',
        verbose_name="Secretaría a la que pertenece (opcional)"
    )
    fecha_creacion_registro = models.DateField(auto_now_add=True, verbose_name="Fecha de Creación del Registro")
    ultima_actualizacion_registro = models.DateTimeField(auto_now=True, verbose_name="Última Actualización del Registro")

    # Personal integrante del Departamento
    personal_integrante = models.ManyToManyField(
        'gestion_personal.Personal',
        blank=True,
        related_name='departamentos_integrados',
        verbose_name="Personal Integrante"
    )

    class Meta:
        verbose_name = "Departamento / Carrera"
        verbose_name_plural = "Departamentos / Carreras"

    def __str__(self):
        return self.nombre

    def clean(self):
        super().clean()
        if self.direccion_superior and self.secretaria_superior:
            raise ValidationError("Un Departamento no puede estar asociado simultáneamente a una Dirección y a una Secretaría directa.")
        if not self.direccion_superior and not self.secretaria_superior:
            raise ValidationError("Un Departamento debe estar asociado al menos a una Dirección o a una Secretaría directa.")


class InstitutoInvestigacion(models.Model):
    """
    Representa un instituto de investigación, asociado a una Secretaría (típicamente Investigación).
    """
    nombre = models.CharField(max_length=150, unique=True, verbose_name="Nombre del Instituto de Investigación")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    secretaria_superior = models.ForeignKey(
        Secretaria,
        on_delete=models.CASCADE,
        related_name='institutos',
        verbose_name="Secretaría a la que pertenece"
    )
    # Campos específicos para Instituto de Investigación
    anio_creacion = models.IntegerField(verbose_name="Año de Creación del Instituto", null=True, blank=True)
    nro_ordenanza_creacion = models.CharField(max_length=100, blank=True, null=True, verbose_name="Número de Ordenanza de Creación")
    ordenanza_creacion_documento = models.ForeignKey(
        'gestion_documental.Documento',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ordenanzas_instituto',
        verbose_name="Ordenanza de Creación (PDF)"
    )
    fecha_creacion_registro = models.DateField(auto_now_add=True, verbose_name="Fecha de Creación del Registro")
    ultima_actualizacion_registro = models.DateTimeField(auto_now=True, verbose_name="Última Actualización del Registro")

    # Personal integrante del Instituto (Many to Many a Personal)
    personal_integrante = models.ManyToManyField(
        'gestion_personal.Personal',
        blank=True,
        related_name='institutos_integrados',
        verbose_name="Personal Integrante"
    )

    class Meta:
        verbose_name = "Instituto de Investigación"
        verbose_name_plural = "Institutos de Investigación"

    def __str__(self):
        return self.nombre

    @property
    def antiguedad_instituto(self):
        """Calcula la antigüedad del instituto en años desde su año de creación."""
        if self.anio_creacion:
            return date.today().year - self.anio_creacion
        return None


# --- Modelos para la Gestión de Responsables por Período ---

class RolResponsabilidad(models.Model):
    """Define los roles de responsabilidad (ej. Decano, Secretario, Director de Instituto, Jefe de Departamento)."""
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre del Rol de Responsabilidad")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción del Rol")

    class Meta:
        verbose_name = "Rol de Responsabilidad"
        verbose_name_plural = "Roles de Responsabilidad"

    def __str__(self):
        return self.nombre


class AsignacionResponsable(models.Model):
    """
    Registra la asignación de un Usuario a un rol de responsable en una unidad organizativa
    por un período específico.
    """
    responsable = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name='responsabilidades_asignadas',
        verbose_name="Responsable (Usuario)"
    )
    rol = models.ForeignKey(
        'gestion_organizacion.RolResponsabilidad',
        on_delete=models.PROTECT,
        related_name='asignaciones',
        verbose_name="Rol de Responsabilidad"
    )
    fecha_inicio = models.DateField(verbose_name="Fecha de Inicio del Período")
    fecha_fin = models.DateField(null=True, blank=True, verbose_name="Fecha de Fin del Período")

    # Relaciones con las unidades organizativas específicas
    secretaria_unidad = models.ForeignKey(
        'gestion_organizacion.Secretaria',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='responsables_historico',
        verbose_name="Secretaría / Órgano Superior"
    )
    direccion_unidad = models.ForeignKey(
        'gestion_organizacion.Direccion',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='responsables_historico',
        verbose_name="Dirección"
    )
    departamento_unidad = models.ForeignKey(
        'gestion_organizacion.Departamento',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='responsables_historico',
        verbose_name="Departamento / Carrera"
    )
    instituto_unidad = models.ForeignKey(
        'gestion_organizacion.InstitutoInvestigacion',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='responsables_historico',
        verbose_name="Instituto de Investigación"
    )

    class Meta:
        verbose_name = "Asignación de Responsable"
        verbose_name_plural = "Asignaciones de Responsables"
        ordering = ['-fecha_inicio']

    def __str__(self):
        unidad = "N/A"
        if self.secretaria_unidad:
            unidad = self.secretaria_unidad.get_nombre_display() # Usar get_nombre_display() para el choice
        elif self.direccion_unidad:
            unidad = self.direccion_unidad.nombre
        elif self.departamento_unidad:
            unidad = self.departamento_unidad.nombre
        elif self.instituto_unidad:
            unidad = self.instituto_unidad.nombre
        return f"{self.responsable.get_full_name()} como {self.rol.nombre} en {unidad} ({self.fecha_inicio} - {self.fecha_fin or 'Actual'})"

    def clean(self):
        super().clean()
        # Validar que solo una unidad organizativa esté asignada
        related_units = [self.secretaria_unidad, self.direccion_unidad, self.departamento_unidad, self.instituto_unidad]
        assigned_units_count = sum(1 for unit in related_units if unit is not None)

        if assigned_units_count > 1:
            raise ValidationError("Una asignación de responsable debe estar vinculada a una única unidad organizativa (Secretaría, Dirección, Departamento o Instituto).")
        if assigned_units_count == 0:
            raise ValidationError("Una asignación de responsable debe estar vinculada al menos a una unidad organizativa.")

        # Validar que la fecha de fin no sea anterior a la de inicio
        if self.fecha_inicio and self.fecha_fin and self.fecha_fin < self.fecha_inicio:
            raise ValidationError("La fecha de fin no puede ser anterior a la fecha de inicio.")