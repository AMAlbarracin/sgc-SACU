# gestion_documental/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse, Http404
from django.template.loader import render_to_string
from django.urls import reverse
from django.db.models import Count # Para estadísticas
from .forms import DocumentoForm, TipoDocumentoForm, ArchivoAdjuntoForm # Asegúrate de importar DocumentoForm
from .models import Documento, TipoDocumento, ArchivoAdjunto
import os
from django.views.decorators.csrf import csrf_exempt
from django.contrib.contenttypes.models import ContentType
import json
from django.db.models import F
import uuid



# Vista para el modal de creación de documento (ya existente, la incluimos para referencia)
def crear_documento_modal_ajax(request):
    form = DocumentoForm()
    return render(request, 'gestion_documental/documento_form_fields.html', {
        'form': form,
        'save_url': reverse('documental:guardar_documento_ajax') # Pasa la URL para el action del form
    })
    
def guardar_documento_ajax(request):
    if request.method == 'POST':
        form = DocumentoForm(request.POST, request.FILES)
        if form.is_valid():
            nuevo_documento = form.save()
            return JsonResponse({
                'success': True,
                'id': nuevo_documento.id,
                'titulo': str(nuevo_documento) # Asume que __str__ de Documento devuelve un título útil
            })
        else:
            html_form = render_to_string('gestion_documental/documento_form_fields.html', {'form': form, 'save_url': reverse('documental:guardar_documento_ajax')}, request=request)
            return JsonResponse({'success': False, 'html': html_form})
    return JsonResponse({'success': False, 'message': 'Método no permitido'}, status=405)

# Vista para el Centro de Documentos (listado principal)
def lista_documentos(request):
    # Obtener todos los documentos
    documentos = Documento.objects.all().order_by('-fecha_creacion')

    # Lógica para filtros (ejemplo básico)
    tipo_documento_id = request.GET.get('tipo_documento')
    estado = request.GET.get('estado')
    search_query = request.GET.get('q')

    if tipo_documento_id:
        documentos = documentos.filter(tipo_documento_id=tipo_documento_id)
    if estado:
        documentos = documentos.filter(estado=estado)
    if search_query:
        documentos = documentos.filter(
            titulo__icontains=search_query
        ) | documentos.filter(
            codigo__icontains=search_query
        ) # Puedes añadir más campos para la búsqueda

    # Datos para los filtros Select2
    tipos_documento = TipoDocumento.objects.all()
    estados_documento = Documento.ESTADO_DOCUMENTO_CHOICES

    # Datos para estadísticas (ejemplo)
    documentos_por_estado = Documento.objects.values('estado').annotate(count=Count('estado'))
    documentos_por_tipo = Documento.objects.values('tipo_documento__nombre').annotate(count=Count('tipo_documento__nombre'))

    context = {
        'documentos': documentos,
        'tipos_documento': tipos_documento,
        'estados_documento': estados_documento,
        'documentos_por_estado': list(documentos_por_estado), # Convertir a lista para JsonResponse si se usa AJAX
        'documentos_por_tipo': list(documentos_por_tipo),
        'search_query': search_query,
        'selected_tipo_documento': tipo_documento_id,
        'selected_estado': estado,
    }
    return render(request, 'gestion_documental/lista_documentos.html', context)

# Vista para ver los detalles de un documento
def detalle_documento(request, pk):
    documento = get_object_or_404(Documento, pk=pk)
    historial = documento.historial.all() # Acceder al historial relacionado
    context = {
        'documento': documento,
        'historial': historial,
    }
    return render(request, 'gestion_documental/detalle_documento.html', context)

# Vista para editar un documento
def editar_documento(request, pk):
    documento = get_object_or_404(Documento, pk=pk)
    if request.method == 'POST':
        form = DocumentoForm(request.POST, request.FILES, instance=documento)
        if form.is_valid():
            form.save()
            return redirect('documental:detalle_documento', pk=documento.pk)
    else:
        form = DocumentoForm(instance=documento)
    return render(request, 'gestion_documental/editar_documento.html', {'form': form, 'documento': documento})

# Vista para descargar un documento
def descargar_documento(request, pk):
    documento = get_object_or_404(Documento, pk=pk)
    file_path = documento.contenido.path
    if os.path.exists(file_path):
        with open(file_path, 'rb') as fh:
            response = HttpResponse(fh.read(), content_type="application/octet-stream")
            response['Content-Disposition'] = 'inline; filename=' + os.path.basename(file_path)
            return response
    raise Http404  


def crear_adjunto_modal_ajax(request):
    """
    Vista que retorna el HTML del formulario para crear un adjunto,
    diseñada para ser cargada de forma dinámica en un modal.
    """
    if request.method == 'GET':
        form = ArchivoAdjuntoForm()
        # Usa render_to_string para obtener el contenido HTML sin renderizar la página completa
        html_form = render_to_string('documental/archivo_adjunto_modal.html', {'form': form}, request=request)
        return HttpResponse(html_form)
    else:
        # Devuelve un error si no es una solicitud GET
        return HttpResponse(status=405) # Método no permitido

  
    
def subir_adjunto_api(request):
    """
    Vista API para subir un archivo adjunto de forma genérica.
    Recibe el archivo, título, el content_type_id y el object_id
    a través de una solicitud POST.
    """
    if request.method == 'POST':
        # Recuperar los datos del formulario y los metadatos genéricos
        content_type_id = request.POST.get('content_type_id')
        object_id = request.POST.get('object_id')
        
        try:
            content_type = get_object_or_404(ContentType, id=content_type_id)
            Model = content_type.model_class()
            parent_object = get_object_or_404(Model, id=object_id)
        except Exception as e:
            return JsonResponse({'success': False, 'error': f'Objeto padre no válido: {str(e)}'}, status=400)
        
        # Crear una instancia del formulario con los datos recibidos
        form = ArchivoAdjuntoForm(request.POST, request.FILES)

        if form.is_valid():
            adjunto = form.save(commit=False)
            adjunto.content_type = content_type
            adjunto.object_id = object_id
            adjunto.save()

            return JsonResponse({'success': True, 'message': 'Archivo adjunto subido exitosamente.'}, status=201)
        else:
            errors = dict(form.errors)
            return JsonResponse({'success': False, 'errors': errors}, status=400)
    
    return JsonResponse({'success': False, 'error': 'Solo se permiten solicitudes POST.'}, status=405)

def subir_adjunto_temp_api(request):
    """
    Vista de API para subir un archivo adjunto temporalmente.
    El archivo se asocia con un título, pero aún no tiene un ContentType/object_id.
    """
    # CORRECCIÓN CLAVE: Buscamos el archivo con el nombre 'archivo' que viene del HTML.
    if 'archivo' not in request.FILES:
        return JsonResponse({
            'success': False, 
            'message': 'No se encontró el archivo en la solicitud.',
            'errors': {'archivo': ['Este campo es obligatorio.']}
        }, status=400) # 400 Bad Request

    archivo = request.FILES['archivo']
    
    try:
        # Crea una instancia del modelo ArchivoAdjunto
        # Usamos 'file' para crear la instancia, asumiendo que ese es el nombre del campo en tu modelo.
        adjunto_temporal = ArchivoAdjunto(
            archivo=archivo, # El modelo espera un campo llamado 'file'
            titulo=request.POST.get('titulo', ''),
        )
        adjunto_temporal.save()
        
        # Devuelve una respuesta JSON con éxito y el ID temporal del adjunto
        return JsonResponse({
            'success': True,
            'message': 'Archivo subido temporalmente.',
            'temp_id': adjunto_temporal.pk,
        }, status=200)

    except Exception as e:
        print(f"Error al subir el adjunto temporal: {e}")
        return JsonResponse({
            'success': False,
            'message': 'Error interno del servidor al procesar el archivo.'
        }, status=500)

def eliminar_adjunto_api(request):
    """
    Vista de API para eliminar un adjunto de manera definitiva.
    Esta vista espera una solicitud POST con el ID del adjunto.
    """
    try:
        # Extraemos el ID del adjunto de los datos de la solicitud POST
        adjunto_id = request.POST.get('adjunto_id')

        # Si el ID no existe, retornamos un error
        if not adjunto_id:
            return JsonResponse({
                'success': False,
                'message': 'No se proporcionó un ID de adjunto.'
            }, status=400) # Código de estado Bad Request

        # Buscamos el objeto Adjunto en la base de datos.
        # Si no se encuentra, get_object_or_404 lanzará una excepción
        adjunto = get_object_or_404(ArchivoAdjunto, pk=adjunto_id)

        # --- LÓGICA DE PERMISOS (CRÍTICA) ---
        # AQUI DEBES VALIDAR SI EL USUARIO PUEDE ELIMINAR ESTE ADJUNTO
        # Por ejemplo:
        # if not request.user.has_perm('documental.delete_adjunto', adjunto):
        #     return JsonResponse({'success': False, 'message': 'No tienes permisos para eliminar este adjunto.'}, status=403) # Código de estado Forbidden

        # Al llamar al método .delete(), Django también se encarga de eliminar
        # el archivo físico asociado si el campo es un FileField.
        adjunto.delete()

        # Si todo fue exitoso, retornamos una respuesta JSON
        return JsonResponse({
            'success': True,
            'message': 'Adjunto eliminado exitosamente.'
        })

    except Exception as e:
        # En caso de cualquier error (por ejemplo, adjunto no encontrado),
        # capturamos la excepción y retornamos un mensaje de error
        return JsonResponse({
            'success': False,
            'message': f'Error al eliminar el adjunto: {str(e)}'
        }, status=500) # Código de estado Internal Server Error
