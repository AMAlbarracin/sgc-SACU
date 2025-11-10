# kpi_dashboard/api/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Count
from gestion_documental.models import Documento
from gestion_personal.models import Personal
from gestion_calidad_core.models import NoConformidad
from django.utils import timezone

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def kpi_documentos(request):
    """KPI de control documental ISO 9001"""
    total = Documento.objects.count()
    por_aprobar = Documento.objects.filter(estado='REVISION').count()
    aprobados = Documento.objects.filter(estado='APROBADO').count()
    obsoletos = Documento.objects.filter(estado='OBSOLETO').count()
    
    # Documentos sin revisión en 90 días
    fecha_limite = timezone.now().date() - timezone.timedelta(days=90)
    vencidos = Documento.objects.filter(
        estado='APROBADO',
        fecha_ultima_revision__lt=fecha_limite
    ).count()
    
    return Response({
        'total': total,
        'por_aprobar': por_aprobar,
        'aprobados': aprobados,
        'obsoletos': obsoletos,
        'vencidos': vencidos,
        'tasa_cumplimiento': (aprobados / total * 100) if total > 0 else 0
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def kpi_personal(request):
    """KPI de gestión de personal"""
    activos = Personal.objects.filter(situacion_activa='ACTIVO').count()
    docentes = Personal.objects.filter(roles_personal__tipo_rol='DOCENTE').distinct().count()
    nodocentes = Personal.objects.filter(roles_personal__tipo_rol='NODOCENTE').distinct().count()
    becarios = Personal.objects.filter(roles_personal__tipo_rol='BECARIO').distinct().count()
    
    return Response({
        'total_activos': activos,
        'docentes': docentes,
        'nodocentes': nodocentes,
        'becarios': becarios
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def kpi_no_conformidades(request):
    """KPI de no conformidades ISO"""
    total = NoConformidad.objects.count()
    abiertas = NoConformidad.objects.filter(estado='ABIERTA').count()
    cerradas = NoConformidad.objects.filter(estado='CERRADA').count()
    
    # NC cerradas en últimos 30 días
    ultimo_mes = timezone.now() - timezone.timedelta(days=30)
    cerradas_mes = NoConformidad.objects.filter(
        estado='CERRADA',
        fecha_cierre__gte=ultimo_mes
    ).count()
    
    # Calcular tiempo promedio de cierre
    cerradas_list = NoConformidad.objects.filter(estado='CERRADA')
    tiempos = []
    
    for nc in cerradas_list:
        if nc.fecha_cierre and nc.fecha_detectada:
            delta = nc.fecha_cierre - nc.fecha_detectada
            tiempos.append(delta.days)
    
    tiempo_promedio = sum(tiempos) / len(tiempos) if tiempos else 0
    
    return Response({
        'total': total,
        'abiertas': abiertas,
        'cerradas': cerradas,
        'cerradas_mes': cerradas_mes,
        'tiempo_promedio_cierre_dias': round(tiempo_promedio, 1)
    })
    
    