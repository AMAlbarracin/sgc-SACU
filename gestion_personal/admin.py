# gestion_personal/admin.py
from django.contrib import admin
from .models import Personal, NivelEducativo, Titulo, RolPersonal, AsignacionUnidad

# Inlines para el admin
class AsignacionUnidadInline(admin.TabularInline):
    #model = RolPersonal.unidades_asignadas.through # Para el ManyToManyField a través de AsignacionUnidad
    model = AsignacionUnidad
    extra = 1
    
    # Para AsignacionUnidad directamente
    fields = ['tipo_unidad', 'unidad_id', 'content_type'] # Mostrar los campos directos
    raw_id_fields = ['content_type'] # Esto es para el ContentType, lo cual puede ser útil


class RolPersonalInline(admin.TabularInline):
    model = RolPersonal
    extra = 1
    # campos de RolPersonal, mostrando u ocultando según el tipo_rol
    # Esto es un poco más complejo en el admin, a veces se prefiere un CustomAdmin para esto
    fields = [
        'tipo_rol', 'nro_expediente_designacion', 'fecha_designacion', 'resolucion_designacion',
        'categoria_docente', 'dedicacion_cargo', 'caracter_cargo',
        'horas_docencia', 'horas_investigacion', 'horas_extension', 'horas_gestion',
        'categoria_agrupamiento',
        'tipo_beca', 'organismo_otorgante', 'fecha_inicio_beca', 'fecha_fin_beca', 'horas_dedicacion_semanal',
    ]
    inlines = [AsignacionUnidadInline]
    # No incluimos unidades_asignadas aquí, se manejarán a través de un inline de AsignacionUnidad si es necesario


@admin.register(Personal)
class PersonalAdmin(admin.ModelAdmin):
    list_display = ('numero_legajo', 'nombre_completo', 'dni', 'fecha_ingreso', 'estamentos_activos')
    search_fields = ('numero_legajo', 'usuario__first_name', 'usuario__last_name', 'dni')
    list_filter = ('fecha_ingreso', 'sexo', 'estado_civil') # Se podría añadir filtro por estamento si se implementa
    inlines = [RolPersonalInline] # Añadir los roles de personal como inline

    # Sobreescribir el método para mostrar los estamentos activos
    #def estamentos_activos(self, obj):
     #   return ", ".join([rol.get_tipo_rol_display() for rol in obj.roles_personal.all()])
    #estamentos_activos.short_description = 'Estamentos'

@admin.register(RolPersonal)
class RolPersonalAdmin(admin.ModelAdmin):
    # La lista de display solo tiene el campo 'personal' para evitar el error
    list_display = ('personal', 'tipo_rol',)
    list_filter = ('tipo_rol',)
    search_fields = ('personal__nombre', 'personal__apellido')

@admin.register(NivelEducativo)
class NivelEducativoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'descripcion')

@admin.register(Titulo)
class TituloAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'nivel_educativo', 'institucion_otorgante', 'fecha_obtencion')
    list_filter = ('nivel_educativo',)
    raw_id_fields = ('documento_titulo',) # Si tienes muchos documentos, esto ayuda


@admin.register(AsignacionUnidad)
class AsignacionUnidadAdmin(admin.ModelAdmin):
    list_display = ('id', 'tipo_unidad', 'unidad_id', 'unidad_objeto')
    list_filter = ('tipo_unidad',)
    
    
    
