# gestion_organizacion/admin.py
from django.contrib import admin
from .models import Secretaria, Direccion, Departamento, InstitutoInvestigacion, RolResponsabilidad, AsignacionResponsable

#admin.site.register(Secretaria)
#admin.site.register(Direccion)
#admin.site.register(Departamento)
#admin.site.register(InstitutoInvestigacion)
#admin.site.register(RolResponsabilidad)
#admin.site.register(AsignacionResponsable)

# Admin para Secretaria
@admin.register(Secretaria)
class SecretariaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'descripcion', 'fecha_creacion_registro', 'ultima_actualizacion_registro')
    search_fields = ('nombre', 'descripcion')
    readonly_fields = ('fecha_creacion_registro', 'ultima_actualizacion_registro')
    # No se usa fieldsets si solo hay unos pocos campos. Si los quieres agrupar, descomentar:
    # fieldsets = (
    #     (None, {
    #         'fields': ('nombre', 'descripcion')
    #     }),
    #     ('Información de Auditoría', {
    #         'fields': ('fecha_creacion_registro', 'ultima_actualizacion_registro'),
    #         'classes': ('collapse',),
    #     }),
    # )

# Admin para Direccion
@admin.register(Direccion)
class DireccionAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'secretaria_superior', 'descripcion', 'ultima_actualizacion_registro')
    list_filter = ('secretaria_superior',)
    search_fields = ('nombre', 'descripcion')
    # raw_id_fields = ('personal_integrante',) # Descomentar si quieres un widget de búsqueda para ManyToMany
    readonly_fields = ('fecha_creacion_registro', 'ultima_actualizacion_registro')

# Admin para Departamento
@admin.register(Departamento)
class DepartamentoAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'direccion_superior', 'secretaria_superior', 'ultima_actualizacion_registro')
    list_filter = ('direccion_superior', 'secretaria_superior')
    search_fields = ('nombre', 'descripcion')
    # raw_id_fields = ('personal_integrante',) # Descomentar si quieres un widget de búsqueda para ManyToMany
    readonly_fields = ('fecha_creacion_registro', 'ultima_actualizacion_registro')

# Admin para InstitutoInvestigacion
@admin.register(InstitutoInvestigacion)
class InstitutoInvestigacionAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'secretaria_superior', 'anio_creacion', 'nro_ordenanza_creacion', 'antiguedad_instituto', 'ultima_actualizacion_registro')
    list_filter = ('secretaria_superior', 'anio_creacion')
    search_fields = ('nombre', 'descripcion', 'nro_ordenanza_creacion')
    # raw_id_fields = ('personal_integrante', 'ordenanza_creacion_documento',) # Descomentar si usas estos ManyToMany/ForeignKey
    readonly_fields = ('fecha_creacion_registro', 'ultima_actualizacion_registro', 'antiguedad_instituto')

# Admin para RolResponsabilidad
@admin.register(RolResponsabilidad)
class RolResponsabilidadAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'descripcion')
    search_fields = ('nombre',)

# Admin para AsignacionResponsable
@admin.register(AsignacionResponsable)
class AsignacionResponsableAdmin(admin.ModelAdmin):
    list_display = ('responsable', 'rol', 'fecha_inicio', 'fecha_fin', 'get_unidad_asignada')
    list_filter = ('rol', 'secretaria_unidad', 'direccion_unidad', 'departamento_unidad', 'instituto_unidad')
    search_fields = ('responsable__first_name', 'responsable__last_name', 'rol__nombre')
    # raw_id_fields = ('responsable',) # Descomentar si usas un widget de búsqueda para Usuario
    # Los campos de unidad se validan en el modelo, aquí solo se muestran
    fieldsets = (
        (None, {
            'fields': ('responsable', 'rol', 'fecha_inicio', 'fecha_fin')
        }),
        ('Unidad Organizativa', {
            'fields': ('secretaria_unidad', 'direccion_unidad', 'departamento_unidad', 'instituto_unidad'),
        }),
    )

    def get_unidad_asignada(self, obj):
        if obj.secretaria_unidad:
            return f"Secretaría: {obj.secretaria_unidad.get_nombre_display()}"
        if obj.direccion_unidad:
            return f"Dirección: {obj.direccion_unidad.nombre}"
        if obj.departamento_unidad:
            return f"Departamento: {obj.departamento_unidad.nombre}"
        if obj.instituto_unidad:
            return f"Instituto: {obj.instituto_unidad.nombre}"
        return "N/A"
    get_unidad_asignada.short_description = 'Unidad Asignada'
