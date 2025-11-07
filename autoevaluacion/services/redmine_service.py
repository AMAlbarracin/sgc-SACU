# autoevaluacion/services/redmine_service.py
"""
Servicio para integración con Redmine.
Crea Issues con la estructura requerida por la autoevaluación ARCU-SUR.
"""

from redminelib import Redmine
from decouple import config

def crear_issue_redmine_simple(registro):
    """
    Crea un Issue básico en Redmine para un registro ARCU-SUR.
    Se usa cuando el registro aún no está vinculado a una NoConformidad.
    """
    url = config('REDMINE_URL')
    api_key = config('REDMINE_API_KEY')
    redmine = Redmine(url, key=api_key)

    # Mapeo de tipo ARCU-SUR a etiqueta
    tipo_map = {
        'favorable': '✅ Favorable',
        'desfavorable': '⚠️ Desfavorable'
    }
    tipo_label = tipo_map.get(registro.tipo_arcusur, '📌 Registro')
    subject = f"[{tipo_label}] {registro.componente.codigo} - {registro.descripcion[:50]}..."

    try:
        issue = redmine.issue.create(
            project_id='calidad',
            subject=subject,
            description=registro.descripcion,
            tracker_id=1,
            priority_id=4
        )
        return issue.id
    except Exception as e:
        print(f"Error al crear Issue en Redmine: {e}")
        return None

def crear_issue_redmine_completo(registro):
    """
    Crea un Issue detallado en Redmine para un registro ARCU-SUR vinculado a una NoConformidad.
    """
    if not registro.no_conformidad:
        return crear_issue_redmine_simple(registro)
    
    url = config('REDMINE_URL')
    api_key = config('REDMINE_API_KEY')
    redmine = Redmine(url, key=api_key)

    nc = registro.no_conformidad
    tipo_label = "✅ Favorable" if registro.tipo_arcusur == 'favorable' else "⚠️ Desfavorable"
    subject = f"[{tipo_label}] {registro.componente.codigo} - {registro.descripcion[:50]}..."
    
    descripcion = f"""
    {registro.descripcion}
    
    === DATOS DE GESTIÓN DE CALIDAD ===
    Componente ARCU-SUR: {registro.componente.codigo} - {registro.componente.nombre}
    Tipo de No Conformidad: {nc.get_tipo_nc_display()}
    Responsable: {nc.responsable_cierre.nombre_completo if nc.responsable_cierre else 'No asignado'}
    Fecha límite: {nc.fecha_planificada_fin if hasattr(nc, 'fecha_planificada_fin') else 'Sin fecha'}
    Estado: {nc.get_estado_display()}
    
    === ACCIONES Y ESTRATEGIAS ===
    Acciones para la mejora: {registro.acciones_mejora or 'No especificadas'}
    Estrategia institucional: {registro.estrategia_institucional or 'No especificada'}
    """

    try:
        issue = redmine.issue.create(
            project_id='calidad',
            subject=subject,
            description=descripcion,
            tracker_id=1,
            due_date=getattr(nc, 'fecha_planificada_fin', None),
            assigned_to_id=1  # Ajusta según tu Redmine
        )
        return issue.id
    except Exception as e:
        print(f"Error al crear Issue en Redmine: {e}")
        return None
    