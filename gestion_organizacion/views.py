# gestion_organizacion/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse
from django.template.loader import render_to_string
from django.contrib.contenttypes.models import ContentType # Necesario para AsignacionUnidad
from django.db import transaction
import json
from django.urls import reverse
from datetime import date

# Importar los modelos de unidad
from .models import Secretaria, Direccion, Departamento, InstitutoInvestigacion, AsignacionResponsable
# Importar los formularios de unidad
from .forms import SecretariaForm, DireccionForm, DepartamentoForm, InstitutoInvestigacionForm

def create_unidad_ajax(request, unit_type):
    forms_map = {
        'secretaria': SecretariaForm,
        'direccion': DireccionForm,
        'departamento': DepartamentoForm,
        'instituto': InstitutoInvestigacionForm,
    }
    template_map = {
        'secretaria': 'gestion_organizacion/secretaria_form_fields.html',
        'direccion': 'gestion_organizacion/direccion_form_fields.html',
        'departamento': 'gestion_organizacion/departamento_form_fields.html',
        'instituto': 'gestion_organizacion/instituto_form_fields.html',
    }
    model_map = {
        'secretaria': Secretaria,
        'direccion': Direccion,
        'departamento': Departamento,
        'instituto': InstitutoInvestigacion,
    }

    FormClass = forms_map.get(unit_type)
    TemplateName = template_map.get(unit_type)
    ModelClass = model_map.get(unit_type)

    if not FormClass or not TemplateName or not ModelClass:
        return JsonResponse({'success': False, 'message': 'Tipo de unidad inválido.'}, status=400)

    if request.method == 'POST':
        form = FormClass(request.POST, request.FILES)
        if form.is_valid():
            try:
                instance = form.save()
                content_type = ContentType.objects.get_for_model(ModelClass)
                return JsonResponse({
                    'success': True,
                    'message': f'{unit_type.capitalize()} creada exitosamente.',
                    'unit_id': instance.pk,
                    'unit_text': str(instance),
                    'content_type_id': content_type.pk,
                    'unit_type': unit_type,
                    'parent_id': getattr(instance, 'secretaria_superior_id', None) or getattr(instance, 'direccion_superior_id', None),
                    'parent_type': 'secretaria' if getattr(instance, 'secretaria_superior_id', None) else ('direccion' if getattr(instance, 'direccion_superior_id', None) else None)
                })
            except Exception as e:
                return JsonResponse({'success': False, 'message': f'Error al guardar la unidad: {str(e)}'})
        else:
            html_form = render_to_string(TemplateName, {'form': form}, request=request)
            return JsonResponse({'success': False, 'html_form': html_form})
    else: # GET
        form = FormClass()
        context = {'form': form}
        html_content = render_to_string(TemplateName, context, request=request)
        return HttpResponse(html_content)


def update_unidad_ajax(request, unit_type, pk):
    forms_map = {
        'secretaria': SecretariaForm,
        'direccion': DireccionForm,
        'departamento': DepartamentoForm,
        'instituto': InstitutoInvestigacionForm,
    }
    template_map = {
        'secretaria': 'gestion_organizacion/secretaria_form_fields.html',
        'direccion': 'gestion_organizacion/direccion_form_fields.html',
        'departamento': 'gestion_organizacion/departamento_form_fields.html',
        'instituto': 'gestion_organizacion/instituto_form_fields.html',
    }
    model_map = {
        'secretaria': Secretaria,
        'direccion': Direccion,
        'departamento': Departamento,
        'instituto': InstitutoInvestigacion,
    }

    FormClass = forms_map.get(unit_type)
    TemplateName = template_map.get(unit_type)
    ModelClass = model_map.get(unit_type)

    if not FormClass or not TemplateName or not ModelClass:
        return JsonResponse({'success': False, 'message': 'Tipo de unidad inválido.'}, status=400)

    instance = get_object_or_404(ModelClass, pk=pk)

    if request.method == 'POST':
        form = FormClass(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            try:
                instance = form.save()
                content_type = ContentType.objects.get_for_model(ModelClass)
                return JsonResponse({
                    'success': True,
                    'message': f'{unit_type.capitalize()} actualizada exitosamente.',
                    'unit_id': instance.pk,
                    'unit_text': str(instance),
                    'content_type_id': content_type.pk,
                    'unit_type': unit_type,
                    'parent_id': getattr(instance, 'secretaria_superior_id', None) or getattr(instance, 'direccion_superior_id', None),
                    'parent_type': 'secretaria' if getattr(instance, 'secretaria_superior_id', None) else ('direccion' if getattr(instance, 'direccion_superior_id', None) else None)
                })
            except Exception as e:
                return JsonResponse({'success': False, 'message': f'Error al actualizar la unidad: {str(e)}'})
        else:
            html_form = render_to_string(TemplateName, {'form': form}, request=request)
            return JsonResponse({'success': False, 'html_form': html_form})
    else: # GET
        form = FormClass(instance=instance)
        context = {'form': form}
        html_content = render_to_string(TemplateName, context, request=request)
        return HttpResponse(html_content)


def delete_unidad_ajax(request, unit_type, pk):
    model_map = {
        'secretaria': Secretaria,
        'direccion': Direccion,
        'departamento': Departamento,
        'instituto': InstitutoInvestigacion,
    }

    ModelClass = model_map.get(unit_type)

    if not ModelClass:
        return JsonResponse({'success': False, 'message': 'Tipo de unidad inválido.'}, status=400)

    instance = get_object_or_404(ModelClass, pk=pk)

    if request.method == 'POST':
        try:
            with transaction.atomic(): # Asegura que la operación sea atómica
                instance.delete()
            return JsonResponse({
                'success': True,
                'message': f'{unit_type.capitalize()} eliminada exitosamente.',
                'unit_id': pk, # Devuelve el ID de la unidad eliminada para el frontend
                'unit_type': unit_type
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'Error al eliminar la unidad: {str(e)}'})
    
    # Para solicitudes GET (mostrar confirmación de eliminación)
    return JsonResponse({
        'success': False,
        'message': f'Por favor, use el método POST para confirmar la eliminación de {unit_type.capitalize()} con ID {pk}.'
    }, status=405) # Método no permitido


def buscar_unidad_modal_ajax(request):
    
    model_map = {
        'secretaria': Secretaria,
        'direccion': Direccion,
        'departamento': Departamento,
        'instituto': InstitutoInvestigacion,
        
    }

    # Parámetros de búsqueda desde la petición AJAX
    search_query = request.GET.get('q', '')
    unit_type = request.GET.get('unit_type', None) # Si se quiere filtrar por tipo específico

    # Obtener todas las unidades o filtrar por tipo/búsqueda
    all_units = []
    
    if unit_type and unit_type in model_map:
        # Si se especifica un tipo, solo busca en ese modelo
        units_queryset = model_map[unit_type].objects.all()
        if search_query:
            units_queryset = units_queryset.filter(nombre__icontains=search_query)
        all_units.extend(units_queryset)
    else:
        # Si no se especifica tipo, busca en todos los modelos de unidad
        for model_class in model_map.values():
            units_queryset = model_class.objects.all()
            if search_query:
                units_queryset = units_queryset.filter(nombre__icontains=search_query)
            all_units.extend(units_queryset)

    # Convertir a un formato que el JS pueda entender (ej. lista de diccionarios)
    # y que incluya el ContentType para la selección de AsignacionUnidad
    units_data = []
    for unit in all_units:
        content_type = ContentType.objects.get_for_model(unit)
        units_data.append({
            'id': unit.pk,
            'nombre': str(unit), # Representación legible
            'content_type_id': content_type.pk,
            'model_name': content_type.model, # 'secretaria', 'direccion', etc.
            'full_value': f"{content_type.pk}-{unit.pk}" # El valor para el select2 de AsignacionUnidad
        })

    # Renderiza un template para mostrar la lista de unidades en el modal
    # Puedes usar una tabla, una lista simple, o lo que quieras para la UI
    context = {
        'units': units_data,
        'search_query': search_query,
        'unit_type': unit_type,
    }
    html_content = render_to_string('gestion_organizacion/unidad_buscar_modal_content.html', context, request=request)
    return HttpResponse(html_content)


# Nueva vista principal del Organigrama
def organigrama_view(request):
    """
    Vista principal que muestra el organigrama y sirve como punto de entrada
    para las operaciones CRUD AJAX.
    """
    # Cargar todas las unidades para construir la jerarquía en el frontend
    secretarias = Secretaria.objects.all().order_by('nombre')
    direcciones = Direccion.objects.all().order_by('nombre')
    departamentos = Departamento.objects.all().order_by('nombre')
    institutos = InstitutoInvestigacion.objects.all().order_by('nombre')

    # Preparar datos para el frontend (Convertimos objetos Django a diccionarios simples)
    secretarias_data = []
    for sec in secretarias:
        secretarias_data.append({
            'id': sec.pk,
            'nombre': sec.get_nombre_display(),
            'type': 'secretaria',
            'children': [] # Inicialmente vacío, se llenará en JS al construir el árbol
        })

    direcciones_data = []
    for dir_obj in direcciones:
        # Una Dirección siempre tiene una secretaria_superior según tu models.py
        parent_id = dir_obj.secretaria_superior_id 
        parent_type = 'secretaria' # El padre de una Dirección es SIEMPRE una Secretaría
        
        direcciones_data.append({
            'id': dir_obj.pk,
            'nombre': dir_obj.nombre,
            'type': 'direccion',
            'parent_id': parent_id,
            'parent_type': parent_type, # <--- Corregido: Ahora incluye el parent_type
            'children': [] 
        })

    departamentos_data = []
    for dep_obj in departamentos:
        parent_id = None
        parent_type = None

        # La lógica de tu modelo indica que un Departamento puede tener
        # direccion_superior O secretaria_superior, pero no ambas.
        if dep_obj.direccion_superior_id:
            parent_id = dep_obj.direccion_superior_id
            parent_type = 'direccion'
        elif dep_obj.secretaria_superior_id:
            parent_id = dep_obj.secretaria_superior_id
            parent_type = 'secretaria'
        
        departamentos_data.append({
            'id': dep_obj.pk,
            'nombre': dep_obj.nombre,
            'type': 'departamento',
            'parent_id': parent_id,
            'parent_type': parent_type # <-- Confirmado: Esta lógica ya estaba correcta.
        })

    institutos_data = []
    for inst_obj in institutos:
        # Según tu models.py, un InstitutoInvestigacion SIEMPRE tiene secretaria_superior,
        # y NO tiene direccion_superior.
        parent_id = inst_obj.secretaria_superior_id
        parent_type = 'secretaria' # El padre de un Instituto es SIEMPRE una Secretaría
        
        institutos_data.append({
            'id': inst_obj.pk,
            'nombre': inst_obj.nombre,
            'type': 'instituto',
            'parent_id': parent_id,
            'parent_type': parent_type # <--- Corregido: Ahora incluye el parent_type
        })

    # Unir todos los datos en un solo diccionario para el JS
    all_units_data = {
        'secretarias': secretarias_data,
        'direcciones': direcciones_data,
        'departamentos': departamentos_data,
        'institutos': institutos_data,
    }
    
    # DEBUG: Imprimir el diccionario Python antes de convertirlo a JSON
    print("DEBUG: all_units_data antes de JSON.dumps:", all_units_data) 

    # Definir las URLs que el frontend necesitará
    organigrama_urls = {
        'create_unidad_ajax_base': reverse('organizacion:create_unidad_ajax', kwargs={'unit_type': 'placeholder'}).replace('placeholder', '__unit_type__'),
        'update_unidad_ajax_base': reverse('organizacion:update_unidad_ajax', kwargs={'unit_type': 'placeholder', 'pk': 0}).replace('placeholder', '__unit_type__').replace('0', '__pk__'),
        'delete_unidad_ajax_base': reverse('organizacion:delete_unidad_ajax', kwargs={'unit_type': 'placeholder', 'pk': 0}).replace('placeholder', '__unit_type__').replace('0', '__pk__'),
        'buscar_unidad_modal_ajax': reverse('organizacion:buscar_unidad_modal_ajax'),
        'get_unidad_choices': reverse('organizacion:get_unidad_choices'), 
        'get_unidad_detail': reverse('organizacion:get_unidad_detail'), 
    }
    
    # DEBUG: Imprimir el diccionario de URLs Python antes de convertirlo a JSON
    print("DEBUG: organigrama_urls antes de JSON.dumps:", organigrama_urls) 


    context = {
        # Estas variables individuales ('secretarias', 'direcciones', etc.) son opcionales
        # si ya estás pasando todo en 'all_units_json'. Las mantengo por si las usas en la plantilla de alguna otra forma.
        'secretarias': secretarias,
        'direcciones': direcciones,
        'departamentos': departamentos,
        'institutos': institutos,
        'all_units_json': json.dumps(all_units_data), # Pasar los datos como JSON string
        'organigrama_urls_json': json.dumps(organigrama_urls)
    }
    return render(request, 'gestion_organizacion/temp_org_test.html', context)


def get_unidad_choices(request):
    """
    Vista AJAX para devolver opciones de unidades (ej. para un select2)
    Puede filtrar por query param 'q' (query) o 'unit_type'.
    """
    search_query = request.GET.get('q', '')
    unit_type_param = request.GET.get('unit_type', None) # Puedes usar esto para filtrar

    # Mapeo de tipos a modelos
    model_map = {
        'secretaria': Secretaria,
        'direccion': Direccion,
        'departamento': Departamento,
        'instituto': InstitutoInvestigacion,
    }

    results = []
    
    # Si se pide un tipo específico
    if unit_type_param and unit_type_param in model_map:
        Model = model_map[unit_type_param]
        queryset = Model.objects.all()
        if search_query:
            queryset = queryset.filter(nombre__icontains=search_query)
        for unit in queryset:
            content_type = ContentType.objects.get_for_model(unit)
            results.append({
                'id': f"{content_type.pk}-{unit.pk}", # Formato para Select2 (content_type_id-unit_id)
                'text': f"{unit.get_nombre_display() if hasattr(unit, 'get_nombre_display') else unit.nombre} ({unit_type_param.capitalize()})"
            })
    else: # Buscar en todos los tipos si no se especifica o el tipo es inválido
        for unit_type, Model in model_map.items():
            queryset = Model.objects.all()
            if search_query:
                queryset = queryset.filter(nombre__icontains=search_query)
            for unit in queryset:
                content_type = ContentType.objects.get_for_model(unit)
                results.append({
                    'id': f"{content_type.pk}-{unit.pk}",
                    'text': f"{unit.get_nombre_display() if hasattr(unit, 'get_nombre_display') else unit.nombre} ({unit_type.capitalize()})"
                })
                
    return JsonResponse({'results': results})



def get_unidad_detail(request):
    """
    Vista AJAX para obtener los detalles de una unidad organizativa específica.
    """
    unit_type = request.GET.get('type')
    unit_pk = request.GET.get('pk')

    if not unit_type or not unit_pk:
        return JsonResponse({'error': 'Parámetros "type" y "pk" son requeridos.'}, status=400)

    unit = None
    if unit_type == 'secretaria':
        unit = get_object_or_404(Secretaria, pk=unit_pk)
    elif unit_type == 'direccion':
        unit = get_object_or_404(Direccion, pk=unit_pk)
    elif unit_type == 'departamento':
        unit = get_object_or_404(Departamento, pk=unit_pk)
    elif unit_type == 'instituto':
        unit = get_object_or_404(InstitutoInvestigacion, pk=unit_pk)
    else:
        return JsonResponse({'error': 'Tipo de unidad no válido.'}, status=400)

    # Preparar los datos para enviar al frontend
    details = {
        'id': unit.pk,
        'nombre': unit.nombre if unit_type != 'secretaria' else unit.get_nombre_display(), # Usa get_nombre_display para Secretaria
        'type': unit_type,
        'descripcion': unit.descripcion,
        'fecha_creacion_registro': unit.fecha_creacion_registro.strftime('%d/%m/%Y'),
        'ultima_actualizacion_registro': unit.ultima_actualizacion_registro.strftime('%d/%m/%Y %H:%M'),
    }

    # Añadir detalles específicos según el tipo de unidad
    if unit_type == 'secretaria':
        # Ejemplo: Obtener el responsable actual (asumiendo que AsignacionResponsable funciona)
        # Esto es más complejo, requeriría una lógica para encontrar el responsable "activo"
        # Simplificado para el ejemplo:
        responsable_actual = AsignacionResponsable.objects.filter(
            secretaria_unidad=unit,
            fecha_inicio__lte=date.today()
        ).order_by('-fecha_inicio').first() # O filtra por fecha_fin=None
        if responsable_actual:
            details['responsable_actual_nombre'] = responsable_actual.responsable.get_full_name()
            details['responsable_actual_rol'] = responsable_actual.rol.nombre
        else:
            details['responsable_actual_nombre'] = 'No asignado'
            details['responsable_actual_rol'] = ''

        # Puedes añadir más campos específicos de Secretaria aquí

    elif unit_type == 'direccion':
        if unit.secretaria_superior:
            details['secretaria_superior_nombre'] = unit.secretaria_superior.get_nombre_display()
        # Puedes añadir más campos específicos de Direccion aquí

    elif unit_type == 'departamento':
        if unit.direccion_superior:
            details['direccion_superior_nombre'] = unit.direccion_superior.nombre
        elif unit.secretaria_superior:
            details['secretaria_superior_nombre'] = unit.secretaria_superior.get_nombre_display()
        # Puedes añadir más campos específicos de Departamento aquí

    elif unit_type == 'instituto':
        if unit.secretaria_superior:
            details['secretaria_superior_nombre'] = unit.secretaria_superior.get_nombre_display()
        # Puedes añadir más campos específicos de Instituto aquí
        details['anio_creacion'] = unit.anio_creacion
        details['nro_ordenanza_creacion'] = unit.nro_ordenanza_creacion
        # Si tienes el modelo Documento, podrías pasar la URL del documento
        # if unit.ordenanza_creacion_documento:
        #    details['ordenanza_creacion_url'] = unit.ordenanza_creacion_documento.url

    return JsonResponse(details)
