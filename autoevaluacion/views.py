# autoevaluacion/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import RegistroAutoevaluacion, Componente
from gestion_calidad_core.models import NoConformidad
from .forms import RegistroAutoevaluacionForm, VincularNoConformidadForm
from .services.redmine_service import crear_issue_redmine_simple, crear_issue_redmine_completo
from django.db.models import Count
from django.http import HttpResponse
from django.utils import timezone
from django.http import JsonResponse
from django.template.loader import render_to_string





def registrar_registro(request):
    if request.method == 'POST':
        # Solo las solicitudes POST pueden ser AJAX
        form = RegistroAutoevaluacionForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                registro = form.save(commit=False)
                registro.estado = 'ABIERTA'  # Estado inicial
                registro.detectado_por = request.user.perfil_personal if hasattr(request.user, 'perfil_personal') else None
                registro.save()
                # Crear Issue en Redmine con la información completa
                issue_id = crear_issue_redmine_simple(registro)
                if issue_id:
                    registro.redmine_issue_id = issue_id
                    registro.save()
                    
                    messages.success(request, '✅ Registro guardado con con Gestion de calidad.')
                else:
                    messages.warning(request, 'Registro guardado localmente. Error en Redmine.')
                registro.save()

                if form.cleaned_data.get('evidencia_archivo'):
                    from .models import Evidencia
                    Evidencia.objects.create(
                        registro=registro,
                        archivo=form.cleaned_data['evidencia_archivo'],
                        descripcion=form.cleaned_data.get('evidencia_descripcion') or 'Evidencia adjunta'
                    )

                # Si es AJAX, devolver JSON
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    registros = RegistroAutoevaluacion.objects.select_related(
                        'componente__dimension'
                    ).order_by('componente__dimension__numero', 'componente__codigo')
                    html_form = render_to_string('autoevaluacion/listar.html', {'registros': registros}, request=request)
                    return JsonResponse({
                        'success': True,
                        'message': '✅ Registro guardado exitosamente.',
                        'html_form': html_form
                    })
                else:
                    # Si no es AJAX, redirigir normalmente
                    messages.success(request, '✅ Registro guardado exitosamente.')
                    return redirect('autoevaluacion:listar_registros')
            
            except Exception as e:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({
                        'success': False,
                        'message': f'❌ Error al guardar: {str(e)}'
                    })
                else:
                    messages.error(request, f'❌ Error al guardar: {str(e)}')
        else:
            # Formulario inválido
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                html_form = render_to_string('autoevaluacion/registrar.html', {'form': form}, request=request)
                return JsonResponse({
                    'success': False,
                    'html_form': html_form
                })
            else:
                messages.error(request, '❌ Por favor corrige los errores del formulario.')
    else:
        # Solicitud GET normal: devolver HTML
        form = RegistroAutoevaluacionForm()
        return render(request, 'autoevaluacion/registrar.html', {'form': form})
    

def listar_registros(request):
    registros = RegistroAutoevaluacion.objects.select_related(
        'componente__dimension'
    ).order_by('componente__dimension__numero', 'componente__codigo')
    
    return render(request, 'autoevaluacion/listar.html', {'registros': registros})

def dashboard_autoevaluacion(request):
    from .models import Dimension, RegistroAutoevaluacion
    
    dimensiones = []
    for dim in Dimension.objects.all().order_by('numero'):
        total = RegistroAutoevaluacion.objects.filter(componente__dimension=dim).count()
        favorables = RegistroAutoevaluacion.objects.filter(
            componente__dimension=dim, tipo_arcusur='favorable'
        ).count()
        desfavorables = total - favorables
        
        dimensiones.append({
            'dimension': dim,
            'total': total,
            'favorables': favorables,
            'desfavorables': desfavorables,
            'porcentaje_favorable': round(favorables / total * 100, 1) if total > 0 else 0
        })
    
    return render(request, 'autoevaluacion/dashboard.html', {'dimensiones': dimensiones})

def generar_informe_autoevaluacion(request):
    from .models import RegistroAutoevaluacion, Dimension
    registros = RegistroAutoevaluacion.objects.select_related(
        'componente__dimension'
    ).order_by('componente__dimension__numero', 'componente__codigo')

    # Agrupar por dimensión
    informe = {}
    for dim in Dimension.objects.all().order_by('numero'):
        informe[dim] = {
            'favorables': [],
            'desfavorables': [],
            'acciones': [],
            'estrategias': []
        }

    for reg in registros:
        dim = reg.componente.dimension
        item = {
            'componente': reg.componente.codigo,
            'descripcion': reg.descripcion
        }
        if reg.tipo == 'favorable':
            informe[dim]['favorables'].append(item)
        else:
            informe[dim]['desfavorables'].append(item)
        
        if reg.acciones_mejora:
            informe[dim]['acciones'].append({
                'componente': reg.componente.codigo,
                'accion': reg.acciones_mejora
            })
        if reg.estrategia_institucional:
            informe[dim]['estrategias'].append({
                'componente': reg.componente.codigo,
                'estrategia': reg.estrategia_institucional
            })

    # Generar texto
    lines = []
    lines.append("INFORME DE AUTOEVALUACIÓN ARCU-SUR")
    lines.append("==================================")
    lines.append(f"Fecha de generación: {timezone.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("")
    
    # Parte I: Aspectos favorables y desfavorables
    lines.append("I. ASPECTOS FAVORABLES Y DESFAVORABLES")
    lines.append("--------------------------------------")
    for dim, data in informe.items():
        lines.append(f"\n{dim}")
        if data['favorables']:
            lines.append("  Aspectos favorables:")
            for fav in data['favorables']:
                lines.append(f"    • {fav['componente']}: {fav['descripcion']}")
        if data['desfavorables']:
            lines.append("  Aspectos desfavorables:")
            for des in data['desfavorables']:
                lines.append(f"    • {des['componente']}: {des['descripcion']}")
        if not data['favorables'] and not data['desfavorables']:
            lines.append("  No se han registrado aspectos para esta dimensión.")
    
    # Parte II: Acciones para la mejora
    lines.append("\n\nII. ACCIONES PARA LA MEJORA")
    lines.append("---------------------------")
    acciones_totales = []
    for data in informe.values():
        acciones_totales.extend(data['acciones'])
    
    if acciones_totales:
        for acc in acciones_totales:
            lines.append(f"• {acc['componente']}: {acc['accion']}")
    else:
        lines.append("No se han registrado acciones para la mejora.")
    
    # Parte III: Estrategias
    lines.append("\n\nIII. ESTRATEGIAS PARA IMPLEMENTACIÓN")
    lines.append("----------------------------------")
    estrategias_totales = []
    for data in informe.values():
        estrategias_totales.extend(data['estrategias'])
    
    if estrategias_totales:
        for est in estrategias_totales:
            lines.append(f"• {est['componente']}: {est['estrategia']}")
    else:
        lines.append("No se han registrado estrategias institucionales.")

    response = HttpResponse("\n".join(lines), content_type='text/plain')
    response['Content-Disposition'] = 'attachment; filename="informe_autoevaluacion.txt"'
    return response

def vincular_no_conformidad(request, registro_id):
    """Vincula un registro ARCU-SUR con una NoConformidad."""
    registro = get_object_or_404(RegistroAutoevaluacion, id=registro_id)
    
    # Solo se puede vincular si es desfavorable y no tiene NC
    if registro.tipo_arcusur != 'desfavorable':
        messages.error(request, '❌ Solo se pueden vincular aspectos desfavorables.')
        return redirect('autoevaluacion:listar_registros')
    
    if registro.no_conformidad:
        messages.info(request, 'ℹ️ Este registro ya está vinculado a una No Conformidad.')
        return redirect('autoevaluacion:listar_registros')
    
    if request.method == 'POST':
        form = VincularNoConformidadForm(request.POST)
        if form.is_valid():
            # Crear NoConformidad
            nc = NoConformidad.objects.create(
                codigo=f"NC_{registro.id}_{timezone.now().strftime('%Y%m%d')}",
                descripcion=registro.descripcion,
                tipo_nc=form.cleaned_data['tipo_nc'],
                estado='ABIERTA',
                responsable_cierre=form.cleaned_data['responsable_cierre'],
                detectado_por=request.user.perfil_personal if hasattr(request.user, 'perfil_personal') else None
            )
            # Vincular con el registro
            registro.no_conformidad = nc
            registro.save()
            
            # Crear Issue en Redmine (versión completa)
            issue_id = crear_issue_redmine_completo(registro)
            if issue_id:
                registro.redmine_issue_id = issue_id
                registro.save()
                messages.success(request, '✅ No Conformidad creada, vinculada y sincronizada con Redmine.')
            else:
                messages.warning(request, '⚠️ No Conformidad creada y vinculada, pero no se pudo conectar con Redmine.')
            
            return redirect('autoevaluacion:listar_registros')
    else:
        form = VincularNoConformidadForm()
    
    return render(request, 'autoevaluacion/vincular_nc.html', {
        'form': form,
        'registro': registro
    })
    
    