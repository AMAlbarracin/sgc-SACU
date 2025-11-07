# gestion_procesos/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse, Http404
from django.template.loader import render_to_string
from django.urls import reverse
from .models import Proceso, SubProceso, Funcion
from .forms import ProcesoForm, SubProcesoForm, FuncionForm
from django.db.models import Prefetch
from gestion_organizacion.models import Secretaria, InstitutoInvestigacion, Departamento

# --- Vistas Principales (HTML) ---

#def lista_procesos(request):
 #   """
  #  Vista principal para listar procesos, subprocesos y funciones.
   # Incluye datos para los modales de creación.
    #"""
    # Obtener todos los procesos y prefetch sus subprocesos y las funciones de esos subprocesos.
    # Se ha eliminado 'funciones_directas' ya que el modelo Funcion solo se relaciona con SubProceso.
    #procesos = Proceso.objects.all().prefetch_related('subprocesos__funciones').order_by('nombre')
    
    # Formularios vacíos para los modales de creación
    #proceso_form = ProcesoForm()
    #subproceso_form = SubProcesoForm()
    #funcion_form = FuncionForm()

    #context = {
     #   'procesos': procesos,
      #  'proceso_form': proceso_form,
       # 'subproceso_form': subproceso_form,
        #'funcion_form': funcion_form,
    #}
    #return render(request, 'gestion_procesos/lista_procesos.html', context)

def lista_procesos(request):
    """
    Vista que muestra la estructura de procesos, subprocesos y funciones
    agrupados por su unidad responsable.
    
    Esta versión incluye diagnósticos para ayudarte a encontrar el problema.
    """
    
    procesos_con_detalle = Proceso.objects.order_by('codigo').prefetch_related(
        Prefetch(
            'subprocesos',
            queryset=SubProceso.objects.order_by('codigo').prefetch_related('funciones')
        ),
        'secretaria_responsable',
        'direccion_responsable',
        'instituto_responsable',
        'departamento_responsable'
    )
    
    
    unidades_y_procesos = {}

    for proceso in procesos_con_detalle:
        unidad = None
        if proceso.secretaria_responsable:
            unidad = proceso.secretaria_responsable
        elif proceso.direccion_responsable:
            unidad = proceso.direccion_responsable
        elif proceso.instituto_responsable:
            unidad = proceso.instituto_responsable
        elif proceso.departamento_responsable:
            unidad = proceso.departamento_responsable
        
        if unidad is None:
            unidad = 'Procesos Sin Unidad'
        
        if unidad not in unidades_y_procesos:
            unidades_y_procesos[unidad] = []
        unidades_y_procesos[unidad].append(proceso)

    context = {
        'unidades_y_procesos': unidades_y_procesos,
    }
    
    return render(request, 'gestion_procesos/lista_procesos.html', context)



# --- Vistas AJAX para Carga de Formularios en Modales ---

# ================================================================
# VISTAS PARA SPROCESO
# ================================================================


def crear_proceso_modal_ajax(request):
    form = ProcesoForm()
    return render(request, 'gestion_procesos/proceso_form_fields.html', {
        'form': form,
        'save_url': reverse('procesos:guardar_proceso_ajax')
    })
    
def guardar_proceso_ajax(request):
    if request.method == 'POST':
        form = ProcesoForm(request.POST)
        if form.is_valid():
            nuevo_proceso = form.save()
            return JsonResponse({
                'success': True,
                'id': nuevo_proceso.id,
                'nombre': str(nuevo_proceso), # Usar __str__ del modelo
            })
        else:
            html_form = render_to_string('gestion_procesos/proceso_form_fields.html', {'form': form, 'save_url': reverse('procesos:guardar_proceso_ajax')}, request=request)
            return JsonResponse({'success': False, 'html': html_form})
    return JsonResponse({'success': False, 'message': 'Método no permitido'}, status=405)

def editar_proceso_ajax(request, pk):
    proceso = get_object_or_404(Proceso, pk=pk)
    if request.method == 'POST':
        form = ProcesoForm(request.POST, instance=proceso)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True})
        else:
            html_form = render_to_string('gestion_procesos/proceso_form_fields.html', {'form': form, 'save_url': reverse('procesos:editar_proceso_ajax', args=[proceso.id])}, request=request)
            return JsonResponse({'success': False, 'html': html_form})
    else: # GET request
        form = ProcesoForm(instance=proceso)
        html_form = render_to_string('gestion_procesos/proceso_form_fields.html', {'form': form, 'save_url': reverse('procesos:editar_proceso_ajax', args=[proceso.id])}, request=request)
        return JsonResponse({'success': True, 'html': html_form})

def eliminar_proceso_ajax(request, pk):
    proceso = get_object_or_404(Proceso, pk=pk)
    if request.method == 'POST':
        try:
            proceso.delete()
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    return JsonResponse({'success': False, 'message': 'Método no permitido'}, status=405)


 # ================================================================
# VISTAS PARA SUBPROCESO
# ================================================================
def crear_subproceso_modal_ajax(request):
    form = SubProcesoForm()
    return render(request, 'gestion_procesos/subproceso_form_fields.html', {
        'form': form,
        'save_url': reverse('procesos:guardar_subproceso_ajax')
    })

def guardar_subproceso_ajax(request):
    if request.method == 'POST':
        form = SubProcesoForm(request.POST)
        if form.is_valid():
            nuevo_subproceso = form.save()
            return JsonResponse({
                'success': True,
                'id': nuevo_subproceso.id,
                'nombre': str(nuevo_subproceso),
                'proceso_id': nuevo_subproceso.proceso_padre.id # Usar proceso_padre
            })
        else:
            html_form = render_to_string('gestion_procesos/subproceso_form_fields.html', {'form': form, 'save_url': reverse('procesos:guardar_subproceso_ajax')}, request=request)
            return JsonResponse({'success': False, 'html': html_form})
    return JsonResponse({'success': False, 'message': 'Método no permitido'}, status=405)

def get_subprocesos_ajax(request):
    """
    Vista AJAX para obtener subprocesos filtrados por un proceso padre.
    """
    proceso_id = request.GET.get('proceso_id')
    print(f"DEBUG VIEWS: Solicitud AJAX para subprocesos. proceso_id: {proceso_id}")
    subprocesos = []
    if proceso_id:
        try:
            subprocesos_queryset = SubProceso.objects.filter(proceso_padre_id=proceso_id).order_by('nombre')
            subprocesos = [{'id': sp.id, 'text': sp.nombre} for sp in subprocesos_queryset]
            print(f"DEBUG VIEWS: Encontrados {len(subprocesos)} subprocesos para el proceso_id {proceso_id}.")
        except ValueError:
            print(f"DEBUG VIEWS: ID de proceso inválido: {proceso_id}")
            pass # Invalid proceso_id
    else:
        print("DEBUG VIEWS: No se proporcionó proceso_id.")
    return JsonResponse({'subprocesos': subprocesos})

def editar_subproceso_ajax(request, pk):
    subproceso = get_object_or_404(SubProceso, pk=pk)
    if request.method == 'POST':
        form = SubProcesoForm(request.POST, instance=subproceso)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True})
        else:
            html_form = render_to_string('gestion_procesos/subproceso_form_fields.html', {'form': form, 'save_url': reverse('procesos:editar_subproceso_ajax', args=[subproceso.id])}, request=request)
            return JsonResponse({'success': False, 'html': html_form})
    else: # GET request
        form = SubProcesoForm(instance=subproceso)
        html_form = render_to_string('gestion_procesos/subproceso_form_fields.html', {'form': form, 'save_url': reverse('procesos:editar_subproceso_ajax', args=[subproceso.id])}, request=request)
        return JsonResponse({'success': True, 'html': html_form})

def eliminar_subproceso_ajax(request, pk):
    subproceso = get_object_or_404(SubProceso, pk=pk)
    if request.method == 'POST':
        try:
            subproceso.delete()
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    return JsonResponse({'success': False, 'message': 'Método no permitido'}, status=405)


# ================================================================
# VISTAS PARA FUNCIONES
# ================================================================

def crear_funcion_modal_ajax(request):
    form = FuncionForm()
    return render(request, 'gestion_procesos/funcion_form_fields.html', {
        'form': form,
        'save_url': reverse('procesos:guardar_funcion_ajax')
    })

def guardar_funcion_ajax(request):
    """
    Vista AJAX para guardar una nueva Función o editar una existente.
    """
    print("DEBUG VIEWS: Accediendo a guardar_funcion_ajax")
    if request.method == 'POST':
        # --- NUEVA DEPURACIÓN: Ver el contenido completo de request.POST ---
        print(f"DEBUG VIEWS: Contenido de request.POST recibido: {request.POST}")
        # --- FIN NUEVA DEPURACIÓN ---

        form = FuncionForm(request.POST)
        
        # --- NUEVA DEPURACIÓN: Verificar si el campo proceso_selector está en el formulario ---
        if 'proceso_selector' in form.fields:
            print(f"DEBUG VIEWS: Campo 'proceso_selector' existe en el formulario.")
            print(f"DEBUG VIEWS: Valor de 'proceso_selector' en form.data: {form.data.get('proceso_selector')}")
        else:
            print(f"DEBUG VIEWS: Campo 'proceso_selector' NO existe en el formulario (definición).")
        # --- FIN NUEVA DEPURACIÓN ---

        if form.is_valid():
            print("DEBUG VIEWS: Formulario de Función es VÁLIDO.")
            funcion = form.save(commit=False)
            # El campo proceso_selector no es parte del modelo Funcion, por lo que no se guarda directamente.
            # Su propósito es filtrar el subproceso_padre en el lado del formulario.
            funcion.save()
            return JsonResponse({'success': True})
        else:
            print(f"DEBUG VIEWS: Formulario de Función NO es VÁLIDO. Errores: {form.errors.as_json()}")
            context = {'form': form}
            html_form = render_to_string('gestion_procesos/funcion_form_fields.html', context, request=request)
            return JsonResponse({'success': False, 'html': html_form})
    
    print("DEBUG VIEWS: Método de solicitud no es POST.")
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def get_funciones_ajax(request):
    """
    Devuelve funciones para un subproceso dado.
    """
    subproceso_id = request.GET.get('subproceso_id')
    funciones = []
    if subproceso_id:
        funciones_queryset = Funcion.objects.filter(subproceso_padre_id=subproceso_id).order_by('nombre')
        funciones = [{'id': f.id, 'text': f.nombre} for f in funciones_queryset]
    return JsonResponse({'funciones': funciones})

def editar_funcion_ajax(request, pk):
    funcion = get_object_or_404(Funcion, pk=pk)
    if request.method == 'POST':
        form = FuncionForm(request.POST, instance=funcion)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True})
        else:
            html_form = render_to_string('gestion_procesos/funcion_form_fields.html', {'form': form, 'save_url': reverse('procesos:editar_funcion_ajax', args=[funcion.id])}, request=request)
            return JsonResponse({'success': False, 'html': html_form})
    else: # GET request
        form = FuncionForm(instance=funcion)
        # Necesitamos el proceso_id para rellenar el selector encadenado
        proceso_id = funcion.subproceso_padre.proceso_padre.id if funcion.subproceso_padre and funcion.subproceso_padre.proceso_padre else None
        form.fields['proceso_selector'].initial = proceso_id
        
        html_form = render_to_string('gestion_procesos/funcion_form_fields.html', {'form': form, 'save_url': reverse('procesos:editar_funcion_ajax', args=[funcion.id])}, request=request)
        return JsonResponse({'success': True, 'html': html_form})


def eliminar_funcion_ajax(request, pk):
    funcion = get_object_or_404(Funcion, pk=pk)
    if request.method == 'POST':
        try:
            funcion.delete()
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    return JsonResponse({'success': False, 'message': 'Método no permitido'}, status=405)





