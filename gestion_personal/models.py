# gestion_personal/models.py
from django.db import models
from django.db.models import Sum
from django.core.exceptions import ValidationError
from datetime import date
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from core.models import Usuario # Importamos el modelo Usuario personalizado
from gestion_organizacion.models import Secretaria, Direccion, Departamento, InstitutoInvestigacion # Para vincular la ubicación del personal
#from gestion_documental.models import Documento # Para adjuntar resoluciones

# --- Modelos Auxiliares para Datos Generales ---
NIVELES_EDUCATIVOS_PREDEFINIDOS = (
    ('PRIMARIO', 'Primario'),
    ('SECUNDARIO', 'Secundario'),
    ('TERCIARIO', 'Terciario'),
    ('UNIVERSITARIO', 'Universitario'),
    ('POSGRADO', 'Posgrado'),
    ('MAESTRIA', 'Maestría'),
    ('DOCTORADO', 'Doctorado'),
    # ¡Puedes añadir o quitar los que necesites aquí!
)

class NivelEducativo(models.Model):
    """Define los niveles educativos (Terciario, Universitario, Posgrado, etc.)."""
    nombre = models.CharField(
        max_length=100, 
        choices=NIVELES_EDUCATIVOS_PREDEFINIDOS, 
        unique=True, # Sigue siendo único
        verbose_name="Nivel Educativo"
    )
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")

    class Meta:
        verbose_name = "Nivel Educativo"
        verbose_name_plural = "Niveles Educativos"

    def __str__(self):
        return self.get_nombre_display()

class Titulo(models.Model):
    """Representa un título académico obtenido por una persona."""
    nombre = models.CharField(max_length=255, verbose_name="Nombre del Título")
    nivel_educativo = models.ForeignKey(
        NivelEducativo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='titulos',
        verbose_name="Nivel Educativo"
    )
    institucion_otorgante = models.CharField(max_length=255, blank=True, null=True, verbose_name="Institución Otorgante")
    fecha_obtencion = models.DateField(blank=True, null=True, verbose_name="Fecha de Obtención")
    documento_titulo = models.ForeignKey(
        'gestion_documental.Documento', # O un FileField si prefieres directamente el archivo aquí
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='titulos_adjuntos',
        verbose_name="Documento del Título (Adjunto)"
    )

    class Meta:
        verbose_name = "Título Obtenido"
        verbose_name_plural = "Títulos Obtenidos"

    def __str__(self):
        nivel_nombre = self.nivel_educativo.nombre if self.nivel_educativo else "Nivel Desconocido"
        institucion_nombre = self.institucion_otorgante if self.institucion_otorgante else "Sin Institución"
        
        return f"{self.nombre} ({nivel_nombre}, {institucion_nombre})"

# --- Modelo Central de Personal ---
class Personal(models.Model):
    """
    Modelo para almacenar información detallada de legajo del personal de la facultad.
    Cada instancia de Personal está vinculada a una instancia de Usuario (cuenta de acceso).
    Contiene campos COMUNES a todo el personal.
    """
    SEXO_CHOICES = (
        ('M', 'Masculino'),
        ('F', 'Femenino'),
        ('X', 'Otro'),
    )
    ESTADO_CIVIL_CHOICES = (
        ('SOLTERO', 'Soltero/a'),
        ('CASADO', 'Casado/a'),
        ('DIVORCIADO', 'Divorciado/a'),
        ('VIUDO', 'Viudo/a'),
        ('UNION_CIVIL', 'Unión Civil'),
    )
    
    SITUACION_ACTIVA_CHOICES = (
        ('ACTIVO', 'Activo'),
        ('LICENCIA', 'Licencia'),
        ('COMISION', 'En Comisión'),
        ('JUBILADO', 'Jubilado'),
        ('RENUNCIA', 'Renuncia'),
    )

    usuario = models.OneToOneField(
        'core.Usuario',
        on_delete=models.SET_NULL, # Si se borra el usuario, el Personal no se borra, solo se desvincula
        null=True, blank=True,
        related_name='perfil_personal',
        verbose_name="Usuario Asociado",
        help_text="Asocia esta persona a una cuenta de usuario del sistema (opcional)."
    )

    nombre = models.CharField(max_length=100, verbose_name="Nombre/s")
    apellido = models.CharField(max_length=100, verbose_name="Apellido/s")
    numero_legajo = models.CharField(max_length=50, unique=True, blank=True, null=True, verbose_name="Número de Legajo")
    fecha_ingreso = models.DateField(blank=True, null=True, verbose_name="Fecha de Ingreso a la Facultad")
    dni = models.CharField(max_length=20, unique=True, blank=True, null=True, verbose_name="DNI")
    fecha_nacimiento = models.DateField(blank=True, null=True, verbose_name="Fecha de Nacimiento")
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES, blank=True, null=True, verbose_name="Sexo")
    estado_civil = models.CharField(max_length=20, choices=ESTADO_CIVIL_CHOICES, blank=True, null=True, verbose_name="Estado Civil")
    direccion = models.CharField(max_length=255, blank=True, null=True, verbose_name="Dirección")
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    email_personal = models.EmailField(blank=True, null=True, verbose_name="Email Personal",
                                        help_text="Correo electrónico personal, si difiere del de la cuenta de usuario.")

    situacion_activa = models.CharField(max_length=20, choices=SITUACION_ACTIVA_CHOICES, default='ACTIVO', verbose_name="Situación Actual")
    fecha_baja = models.DateField(null=True, blank=True, verbose_name="Fecha de Baja")
    razon_baja = models.TextField(blank=True, null=True, verbose_name="Razón de Baja")
    
    # Auditoría
    fecha_creacion_registro = models.DateField(auto_now_add=True, verbose_name="Fecha de Creación del Registro")
    ultima_actualizacion_registro = models.DateTimeField(auto_now=True, verbose_name="Última Actualización del Registro")

    
    # Relación de muchos a muchos con Títulos obtenidos
    titulos_obtenidos = models.ManyToManyField(
        Titulo,
        blank=True,
        related_name='personal_con_titulo',
        verbose_name="Títulos Obtenidos"
    )

    class Meta:
        verbose_name = "Personal"
        verbose_name_plural = "Personal de la Facultad"

    def __str__(self):
        return f"{self.nombre_completo} (Legajo: {self.numero_legajo})"
    
    @property
    def nombre_completo(self):
        # Primero intenta usar el nombre del usuario si está asociado
        if self.usuario and self.usuario.first_name and self.usuario.last_name:
            return f"{self.usuario.first_name} {self.usuario.last_name}"
        # Si no hay usuario asociado o no tiene nombre/apellido, usa los campos del Personal
        return f"{self.apellido}, {self.nombre}"
    
    @property
    def estamentos_activos(self):
        """Devuelve una lista de estamentos activos para este personal."""
        # Se actualizará para buscar los RolesPersonal
        return [rol.get_tipo_rol_display() for rol in self.roles_personal.all()]

    @property
    def edad(self):
        """Calcula la edad del personal."""
        if self.fecha_nacimiento:
            today = date.today()
            return today.year - self.fecha_nacimiento.year - ((today.month, today.day) < (self.fecha_nacimiento.month, self.fecha_nacimiento.day))
        return None

    
    
    @property
    def antiguedad(self):
        """
        Calcula la antigüedad del personal en años y meses.
        Se ha corregido para manejar el caso en que fecha_ingreso sea nulo.
        """
        if not self.fecha_ingreso:
            return None # O un mensaje como "N/A"
        
        today = date.today()
        delta = today - self.fecha_ingreso
        
        years = delta.days // 365
        remaining_days = delta.days % 365
        months = remaining_days // 30
        
        return f"{years} años, {months} meses"
    
    @property
    def unidades_asignadas(self):
        """
        Devuelve una lista con los nombres de todas las unidades
        asignadas al personal (a través de sus roles).
        """
        unidades = []
        for rol in self.roles_personal.all():
            for asignacion in rol.asignaciones_unidad.all():
                if asignacion.unidad_objeto:
                    nombre = getattr(asignacion.unidad_objeto, 'nombre', None)
                    if nombre:
                        unidades.append(nombre)
        return list(set(unidades))  # set() para evitar duplicados

    
# --- NUEVOS MODELOS PARA ROLES Y ASIGNACIONES ---

class AsignacionUnidad(models.Model):
    """
    Modelo intermedio para asociar un RolPersonal con una o varias unidades organizativas.
    """
    TIPO_UNIDAD_CHOICES = (
        ('SECRETARIA', 'Secretaría'),
        ('DIRECCION', 'Dirección'),
        ('DEPARTAMENTO', 'Departamento/Carrera'),
        ('INSTITUTO', 'Instituto de Investigación'),
    )
    tipo_rol = models.ForeignKey('RolPersonal', on_delete=models.CASCADE,
                                     related_name='asignaciones_unidad', verbose_name="Rol de Personal Asociado")
    # No usamos ForeignKey directo aquí, sino un campo para el ID y otro para el tipo
    # Esto es para permitir flexibilidad y no restringir a un solo tipo de unidad por campo
    tipo_unidad = models.CharField(max_length=20, choices=TIPO_UNIDAD_CHOICES, verbose_name="Tipo de Unidad")
    unidad_id = models.PositiveIntegerField(verbose_name="ID de la Unidad") # Para guardar la PK de la unidad

    # Usaremos ContentType y GenericForeignKey para apuntar a diferentes modelos de unidad    

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    unidad_objeto = GenericForeignKey('content_type', 'unidad_id')
    
    # También puedes tener campos de fecha aquí, si aplican a la asignación de unidad
    fecha_desde = models.DateField(null=True, blank=True, verbose_name="Fecha Desde Asignación")
    fecha_hasta = models.DateField(null=True, blank=True, verbose_name="Fecha Hasta Asignación")


    class Meta:
        verbose_name = "Asignación de Unidad"
        verbose_name_plural = "Asignaciones de Unidades"
        # Para evitar duplicados de la misma unidad en el mismo rol
        unique_together = ('tipo_rol', 'content_type', 'unidad_id')

    def __str__(self):
        return f"{self.get_tipo_unidad_display()}: {getattr(self.unidad_objeto, 'nombre', 'N/A')}"


    def get_unidad_model(self):
        if self.tipo_unidad == 'SECRETARIA':
            return Secretaria
        elif self.tipo_unidad == 'DIRECCION':
            return Direccion
        elif self.tipo_unidad == 'DEPARTAMENTO':
            return Departamento
        elif self.tipo_unidad == 'INSTITUTO':
            return InstitutoInvestigacion
        return None

    def clean(self):
        super().clean()

        # Si no hay tipo_unidad ni unidad_id → formulario vacío, ignoramos validación
        if not self.tipo_unidad and not self.unidad_id:
            return  

        # Solo validamos consistencia si ya tenemos ambos valores
        if self.tipo_unidad and self.unidad_id:
            # content_type puede que todavía no se haya seteado → no forzar
            if not self.content_type_id:
                return  

            # Validar que el objeto realmente exista
            try:
                obj = self.content_type.get_object_for_this_type(pk=self.unidad_id)
            except Exception:
                raise ValidationError("No se encontró el objeto de unidad correspondiente al ID y tipo especificados.")

            # Validar que el tipo de unidad coincide con el modelo
            model_expected = self.get_unidad_model()
            if model_expected and not isinstance(obj, model_expected):
                raise ValidationError(
                    f"El tipo de unidad debe ser {self.get_tipo_unidad_display()} para el objeto seleccionado."
                )
                
            
    def save(self, *args, **kwargs):
        """
        Autocompletar el content_type antes de guardar.
        """
        if self.tipo_unidad and not self.content_type:
            model_expected = self.get_unidad_model()
            if model_expected:
                self.content_type = ContentType.objects.get_for_model(model_expected)
        super().save(*args, **kwargs)

class RolPersonal(models.Model):
    """
    Representa un rol o estamento que una persona de Personal puede tener (ej. Docente, No Docente, Becario).
    Una persona puede tener múltiples roles.
    """
    TIPO_ROL_CHOICES = (
        ('DOCENTE', 'Docente'),
        ('NODOCENTE', 'No Docente'),
        ('BECARIO', 'Becario'),
    )

    personal = models.ForeignKey(Personal, on_delete=models.CASCADE, related_name='roles_personal', verbose_name="Personal Asociado")
    tipo_rol = models.CharField(max_length=20, choices=TIPO_ROL_CHOICES, verbose_name="Tipo de Rol/Estamento")
    
    # Campos comunes a todos los roles que antes estaban en los detalles
    nro_expediente_designacion = models.CharField(max_length=100, blank=True, null=True, verbose_name="Nro. de Expediente de Designación")
    fecha_designacion = models.DateField(blank=True, null=True, verbose_name="Fecha de Designación")
    resolucion_designacion = models.ForeignKey('gestion_documental.ArchivoAdjunto', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Resolución de Designación")

    # Campos específicos para Docente
    CATEGORIA_DOCENTE_CHOICES = (
        ('TITULAR', 'Titular'), ('ADJUNTO', 'Adjunto'), ('JTP', 'Jefe de Trabajos Prácticos'),
        ('AYUDANTE_PRIMERA', 'Ayudante de Primera'), ('AYUDANTE_SEGUNDA', 'Ayudante de Segunda'),
        ('INSTRUCTOR', 'Instructor'), ('ASOCIADO', 'Asociado'),
    )
    DEDICACION_CARGO_CHOICES = (
        ('EXCLUSIVA', 'Exclusiva'), ('SEMIEXCLUSIVA', 'Semi-Exclusiva'), ('SIMPLE', 'Simple'),
    )
    CARACTER_CARGO_CHOICES = (
        ('REGULAR', 'Regular'), ('INTERINO', 'Interino'), ('SUPLENTE', 'Suplente'), ('CONTRATO', 'Contrato'),
    )
    categoria_docente = models.CharField(max_length=50, choices=CATEGORIA_DOCENTE_CHOICES, blank=True, null=True, verbose_name="Categoría Docente")
    dedicacion_cargo = models.CharField(max_length=50, choices=DEDICACION_CARGO_CHOICES, blank=True, null=True, verbose_name="Dedicación del Cargo")
    caracter_cargo = models.CharField(max_length=50, choices=CARACTER_CARGO_CHOICES, blank=True, null=True, verbose_name="Carácter del Cargo")
    horas_docencia = models.PositiveIntegerField(default=0, verbose_name="Horas Docencia")
    horas_investigacion = models.PositiveIntegerField(default=0, verbose_name="Horas Investigación")
    horas_extension = models.PositiveIntegerField(default=0, verbose_name="Horas Extensión")
    horas_gestion = models.PositiveIntegerField(default=0, verbose_name="Horas Gestión")

    # Campos específicos para No Docente
    CATEGORIA_NODOCENTE_CHOICES = (
        ('ADMINISTRATIVO', 'Administrativo'), ('SERVICIOS GRALES Y MANTENIMIENTO', 'Servicios grales y Mantenimiento'), ('TECNICO', 'Tecnico'),        
    )
    CATEGORIA_AGRUPAMIENTO_CHOICES = (
        ('AGRUP_1', 'Agrupamiento 1'), ('AGRUP_2', 'Agrupamiento 2'),('AGRUP_3', 'Agrupamiento 3'), ('AGRUP_4', 'Agrupamiento 4'), ('AGRUP_5', 'Agrupamiento 5'), ('AGRUP_6', 'Agrupamiento 6'), ('AGRUP_7', 'Agrupamiento '),
    )
    categoria_nodocente = models.CharField(max_length=50, choices=CATEGORIA_NODOCENTE_CHOICES, blank=True, null=True, verbose_name="Categoría Nodocente")
    
    categoria_agrupamiento = models.CharField(max_length=50, choices=CATEGORIA_AGRUPAMIENTO_CHOICES, blank=True, null=True, verbose_name="Categoría de Agrupamiento")
    # Caracter del cargo también aplica a no docente, así que se mantiene aquí.

    # Campos específicos para Becario
    TIPO_BECA_CHOICES = (
        ('CONICET', 'CONICET'), ('SECYT', 'SECyT'), ('UNSJ', 'UNSJ'), # Ejemplos
        ('OTRA', 'Otra'),
    )
    tipo_beca = models.CharField(max_length=50, choices=TIPO_BECA_CHOICES, blank=True, null=True, verbose_name="Tipo de Beca")
    organismo_otorgante = models.CharField(max_length=255, blank=True, null=True, verbose_name="Organismo Otorgante")
    fecha_inicio_beca = models.DateField(blank=True, null=True, verbose_name="Fecha de Inicio de Beca")
    fecha_fin_beca = models.DateField(blank=True, null=True, verbose_name="Fecha de Fin de Beca")
    horas_dedicacion_semanal = models.PositiveIntegerField(blank=True, null=True, verbose_name="Horas de Dedicación Semanal")

    
    class Meta:
        verbose_name = "Rol de Personal"
        verbose_name_plural = "Roles de Personal"
        # Una persona no debería tener el mismo tipo de rol dos veces (ej. dos roles de Docente)
        unique_together = ('personal', 'tipo_rol')

    def __str__(self):
        return f"{self.personal.nombre_completo} - {self.get_tipo_rol_display()}"

    def clean(self):
        super().clean()
        if self.tipo_rol == 'DOCENTE':
            # Validar que los campos de docente estén llenos si es necesario
            if not self.categoria_docente:
                raise ValidationError({'categoria_docente': 'Este campo es requerido para roles Docente.'})
            # ... otras validaciones específicas de docente
        elif self.tipo_rol == 'NODOCENTE':
            if not self.categoria_agrupamiento:
                 raise ValidationError({'categoria_agrupamiento': 'Este campo es requerido para roles No Docente.'})
            # ... otras validaciones específicas de no docente
        elif self.tipo_rol == 'BECARIO':
            if not self.tipo_beca:
                 raise ValidationError({'tipo_beca': 'Este campo es requerido para roles Becario.'})
            # ... otras validaciones específicas de becario

        # Asegurar que no se asignen campos de un rol a otro
        if self.tipo_rol != 'DOCENTE':
            self.categoria_docente = None; self.dedicacion_cargo = None; self.caracter_cargo = None;
            self.horas_docencia = 0; self.horas_investigacion = 0; self.horas_extension = 0; self.horas_gestion = 0;
        if self.tipo_rol != 'NODOCENTE':
            self.categoria_agrupamiento = None; # Caracter_cargo es común
        if self.tipo_rol != 'BECARIO':
            self.tipo_beca = None; self.organismo_otorgante = None;
            self.fecha_inicio_beca = None; self.fecha_fin_beca = None; self.horas_dedicacion_semanal = None;

    @property
    def total_horas_distribucion(self):
        if self.tipo_rol == 'DOCENTE':
            return self.horas_docencia + self.horas_investigacion + self.horas_extension + self.horas_gestion
        return 0


