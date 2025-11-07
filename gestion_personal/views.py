# gestion_personal/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.forms import formset_factory, modelformset_factory
from django.views.generic.edit import FormView

from django.http import JsonResponse, HttpResponse
from django.template.loader import render_to_string
from django.db import transaction
from django.forms import inlineformset_factory # Ya lo tienes, pero lo usaremos más
from django.conf import settings # Importar settings para usar STATIC_URL si es necesario
from django.urls import reverse
from core.models import Usuario
from django.contrib.contenttypes.models import ContentType
from django.db.models import Q, Count
from weasyprint import HTML, CSS
from django.db.models import Case, When, Value, IntegerField
from django.template.loader import get_template
import logging, traceback

from .models import (
    Personal, Titulo, NivelEducativo, RolPersonal, AsignacionUnidad 
)
from gestion_organizacion.models import (
    Secretaria, Direccion, Departamento, InstitutoInvestigacion
)
# Asegúrate de importar Documento desde su ubicación correcta, si no está en gestion_personal.models
from gestion_documental.models import Documento, ArchivoAdjunto # Renombrado para evitar conflicto si ya tienes Documento en .models

from django.contrib.contenttypes.models import ContentType # Para AsignacionUnidad

from .forms import (
    PersonalForm, TituloForm, RolPersonalForm, RolPersonalFormSet, AsignacionUnidadFormSet, AsignacionUnidadForm, RolPersonalFormSet_Editar
)
# Importar el formulario de Documento desde gestion_documental.forms
from gestion_documental.forms import DocumentoForm, ArchivoAdjuntoForm # Asumiendo que DocumentoForm está aquí o lo crearás.

# Importar formularios de unidad
from gestion_organizacion.forms import (
    SecretariaForm, DireccionForm, DepartamentoForm, InstitutoInvestigacionForm
)

from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.core.files.storage import FileSystemStorage
from django.db.models import F
from django.db import transaction


def lista_personal(request):
    """
    Carga la lista de personal para mostrar en la página principal,
    incluyendo los datos para las tarjetas de resumen.
    
    Esta versión corregida pasa la lista de datos procesados
    al contexto de la plantilla.
    """
    # 1. Cargar el personal con prefetch_related para optimizar las consultas.
    personal_list = Personal.objects.all().order_by('apellido', 'nombre').prefetch_related(
        'roles_personal__asignaciones_unidad'
    )
    
    # 2. Cálculo para las tarjetas de resumen (Activo / De Baja)
    personal_activos = personal_list.filter(situacion_activa='ACTIVO')
    personal_baja = personal_list.exclude(situacion_activa='ACTIVO')

    # 3. Contar personal por unidad organizativa
    secretaria_count = Personal.objects.filter(roles_personal__asignaciones_unidad__content_type__model='secretaria').distinct().count()
    direccion_count = Personal.objects.filter(roles_personal__asignaciones_unidad__content_type__model='direccion').distinct().count()
    departamento_count = Personal.objects.filter(roles_personal__asignaciones_unidad__content_type__model='departamento').distinct().count()
    instituto_count = Personal.objects.filter(roles_personal__asignaciones_unidad__content_type__model='institutoinvestigacion').distinct().count()

    # 4. Obtener una lista única de todas las unidades de asignación para el filtro del frontend
    unidades_tipos = ['secretaria', 'direccion', 'departamento', 'institutoinvestigacion']
    unidades_list = []
    
    for model_name in unidades_tipos:
        try:
            model = ContentType.objects.get(model=model_name).model_class()
            unidades_list.extend(list(model.objects.all().values('id', 'nombre')))
        except ContentType.DoesNotExist:
            continue
            
    # 5. Crear la lista con los datos procesados de estamentos y unidades
    #    Esta es la variable CRÍTICA que necesitas pasar a la plantilla.
    personal_data_list = []
    for persona in personal_list:
        estamentos = {rol.get_tipo_rol_display() for rol in persona.roles_personal.all()}
        unidades = {
            str(asignacion.unidad_objeto)
            for rol in persona.roles_personal.all()
            for asignacion in rol.asignaciones_unidad.all()
            if asignacion.unidad_objeto
        }

        personal_data_list.append({
            "persona": persona,
            "estamentos": ", ".join(sorted(estamentos)),
            "unidades": ", ".join(sorted(unidades)),
        })

    # 6. Preparar el diccionario de contexto para la plantilla
    context = {
        'personal_data_list': personal_data_list, # <--- AHORA PASAMOS LA VARIABLE CORRECTA
        'personal_list': personal_list, # Se mantiene para que los contadores funcionen
        'personal_activos': personal_activos,
        'personal_baja': personal_baja,
        'secretaria_count': secretaria_count,
        'direccion_count': direccion_count,
        'departamento_count': departamento_count,
        'instituto_count': instituto_count,
        'unidades_list': unidades_list,
    }
    return render(request, 'gestion_personal/personal_list_content.html', context)


def detalle_personal(request, pk):
    personal = get_object_or_404(Personal, pk=pk)
    roles_personal = personal.roles_personal.all().select_related()  
    return render(request, 'gestion_personal/personal_detail_content.html', {
        'title': f'Detalle del Personal: {personal.nombre_completo}',
        'personal': personal,
        'roles_personal': roles_personal,
    })
    
# utils.py o al inicio de views.py
def form_errors_to_dict(form, prefix=''):
    errors = {}
    for field, field_errors in form.errors.items():
        key = f'{prefix}{field}' if field else prefix
        # Django >=3.1: get_json_data disponible
        if hasattr(field_errors, 'get_json_data'):
            errors[key] = [e.get('message', str(e)) for e in field_errors.get_json_data()]
        else:
            errors[key] = [str(e) for e in field_errors]
    if form.non_field_errors():
        errors[f'{prefix}__all__'] = [str(e) for e in form.non_field_errors()]
    return errors


logger = logging.getLogger(__name__)

def build_form_response(form, formsets=None):
    """Centraliza armado de respuesta JSON con errores"""
    errors = form.errors.get_json_data()
    if formsets:
        for prefix, fs in formsets.items():
            if not fs.is_valid():
                errors[prefix] = fs.errors
    return errors


# ---------------------------------------------------
# CREAR PERSONAL COMPLETO
# ---------------------------------------------------
# --- Crear Personal con Roles y Unidades ---

#@transaction.atomic
#def crear_personal_completo(request):
    logger.info(">>> [CREAR] Iniciando creación de Personal completo")

    if request.method == "POST":
        logger.debug("[CREAR] Método POST recibido con datos: %s", request.POST.dict())

        personal_form = PersonalForm(request.POST, request.FILES)
        # USAR un prefix consistente ('roles_personal')
        asignacion_rol_formset = RolPersonalFormSet(request.POST, request.FILES, prefix='roles_personal')

        logger.debug("[CREAR] Validando PersonalForm y RolFormset...")

        # Construimos los formsets anidados (por cada form del formset padre) para validación
        nested_formsets = []  # lista de tuplas (form_rol, asignacion_unidad_formset)
        for form_rol in asignacion_rol_formset.forms:
            nested_prefix = f"{form_rol.prefix}-asignacionunidad"   # <-- usar form_rol.prefix
            fs = AsignacionUnidadFormSet(request.POST, request.FILES, prefix=nested_prefix, instance=form_rol.instance)
            nested_formsets.append((form_rol, fs))

        # Validaciones: primero form padre y roles, luego cada nested (saltando roles marcados DELETE)
        form_valid = personal_form.is_valid()
        roles_valid = asignacion_rol_formset.is_valid()
        nested_valid = True
        if roles_valid:
            for form_rol, fs in nested_formsets:
                # si el form_rol está marcado para borrado, no validamos su nested
                if form_rol.cleaned_data.get('DELETE', False):
                    continue
                if not fs.is_valid():
                    nested_valid = False
                    break
        else:
            nested_valid = False

        if form_valid and roles_valid and nested_valid:
            logger.info("[CREAR] PersonalForm y RolFormset válidos, y formsets anidados válidos. Procediendo a guardar...")

            try:
                # 1) Guardar Personal
                personal_instance = personal_form.save()
                logger.info("[CREAR] Personal creado con ID=%s", personal_instance.id)

                # 2) Guardar roles (formset padre) en modo commit=False para linkear correctamente
                asignacion_rol_formset.instance = personal_instance
                rol_instances = asignacion_rol_formset.save(commit=False)

                # Manejar borrados (si hubieran) y guardar nuevos/actualizados
                # Primero eliminar los que estén en deleted_forms
                for deleted_form in asignacion_rol_formset.deleted_forms:
                    if deleted_form.instance.pk:
                        logger.info("[CREAR] Eliminando Rol (pre-save) ID=%s", deleted_form.instance.pk)
                        deleted_form.instance.delete()

                # Guardar cada rol (usando zip para emparejar form y instance)
                for form_rol, rol_obj in zip(asignacion_rol_formset.forms, rol_instances):
                    if form_rol.cleaned_data.get('DELETE', False):
                        # si fue marcado DELETE, ya lo manejamos arriba
                        continue

                    # Asegurar la relación con personal y guardar
                    rol_obj.personal = personal_instance
                    rol_obj.save()
                    logger.info("[CREAR] Rol guardado con ID=%s para Personal ID=%s", rol_obj.id, personal_instance.id)

                    # 3) Guardar formset anidado correspondiente a este form_rol
                    nested_prefix = f"{form_rol.prefix}-asignacionunidad"
                    asignacion_unidad_formset = AsignacionUnidadFormSet(
                        request.POST, request.FILES, instance=rol_obj, prefix=nested_prefix
                    )

                    if asignacion_unidad_formset.is_valid():
                        asignaciones = asignacion_unidad_formset.save(commit=False)
                        for asignacion in asignaciones:
                            # ligar correctamente la asignación con el rol guardado
                            if hasattr(asignacion, 'rol_personal'):
                                asignacion.rol_personal = rol_obj
                            else:
                                logger.error(
                                    "[CREAR] AsignacionUnidadFormSet inválido. errors=%s non_form_errors=%s",
                                    asignacion_unidad_formset.errors,
                                    asignacion_unidad_formset.non_form_errors(),
                                )
                                try:
                                    asignacion.tipo_rol = rol_obj
                                except Exception:
                                    pass
                            asignacion.save()
                        # también borrar forms marcados para delete en este formset
                        for del_form in asignacion_unidad_formset.deleted_forms:
                            if del_form.instance.pk:
                                del_form.instance.delete()

                        logger.info("[CREAR] Guardadas %s asignaciones para Rol ID=%s", len(asignaciones), rol_obj.id)
                    else:
                        logger.error("[CREAR] Error inesperado: nested formset inválido en save para Rol ID=%s: %s", rol_obj.id, asignacion_unidad_formset.errors)
                        transaction.set_rollback(True)
                        return JsonResponse({"success": False, "errors": {"nested": asignacion_unidad_formset.errors}}, status=400)

                try:
                    asignacion_rol_formset.save_m2m()
                except Exception:
                    logger.debug("[CREAR] save_m2m no aplicable o falló silenciosamente")

                logger.info(">>> [CREAR] Personal completo creado con éxito")
                return JsonResponse({"success": True, "message": "Personal creado con éxito.", "redirect_url": reverse("personal:lista_personal")})

            except Exception as e:
                logger.exception("[CREAR] Excepción inesperada durante la creación: %s", str(e))
                transaction.set_rollback(True)
                return JsonResponse({"success": False, "errors": {"exception": str(e)}}, status=500)

        else:
            logger.error("[CREAR] Errores detectados en formularios principales o en formsets anidados")
            logger.debug("[CREAR] PersonalForm errors: %s", personal_form.errors)
            logger.debug("[CREAR] RolFormset errors: %s", asignacion_rol_formset.errors)
            # Recolectar errores anidados para depuración
            nested_errors = {}
            for form_rol, fs in nested_formsets:
                if fs.errors:
                    nested_errors[form_rol.prefix] = fs.errors

            return JsonResponse({
                "success": False,
                "errors": {
                    "personal_form": personal_form.errors,
                    "asignacion_rol_formset": asignacion_rol_formset.errors,
                    "nested_formsets": nested_errors,
                }
            }, status=400)

    else:
        logger.info("[CREAR] Cargando formulario inicial para crear Personal")

        personal_form = PersonalForm()
        asignacion_rol_formset = RolPersonalFormSet(prefix='roles_personal')  

        # Asignar formset de unidades a cada rol
        for form_rol in asignacion_rol_formset:
            form_rol.asignacionunidad = AsignacionUnidadFormSet(
                prefix=f"{form_rol.prefix}-asignacionunidad",
                instance=form_rol.instance
            )

        # Form vacío de unidad para usar como plantilla global en el template
        asignacion_unidad_empty_form = AsignacionUnidadForm(prefix="__prefix__")

        return render(request, "gestion_personal/personal_form_container.html", {
            "personal_form": personal_form,
            "asignacion_rol_formset": asignacion_rol_formset,
            "asignacion_unidad_empty_form": asignacion_unidad_empty_form,  
            "personal": None,
            "title": "Crear Personal"
        })
    
    
# --- Editar Personal existente ---
#@transaction.atomic
#def editar_personal_completo(request, pk):
    logger.info(">>> [EDITAR] Iniciando edición de Personal con ID=%s", pk)

    personal_instance = get_object_or_404(Personal, pk=pk)

    RolPersonalFormSet_Editar = inlineformset_factory(
        Personal,
        RolPersonal,
        form=RolPersonalForm,
        extra=0,
        can_delete=True
    )

    if request.method == "POST":
        logger.debug("[EDITAR] Método POST recibido con datos: %s", request.POST.dict())

        personal_form = PersonalForm(request.POST, request.FILES, instance=personal_instance)
        asignacion_rol_formset = RolPersonalFormSet_Editar(request.POST, request.FILES, instance=personal_instance, prefix='roles_personal')

        logger.debug("[EDITAR] Validando formularios principales...")

        nested_pairs = []
        for form_rol in asignacion_rol_formset.forms:
            nested_prefix = f'{form_rol.prefix}-asignacionunidad'
            unidad_fs = AsignacionUnidadFormSet(request.POST, request.FILES, instance=form_rol.instance, prefix=nested_prefix)
            nested_pairs.append((form_rol, unidad_fs))

        form_valid = personal_form.is_valid()
        roles_valid = asignacion_rol_formset.is_valid()
        nested_valid = True
        if roles_valid:
            for form_rol, unidad_fs in nested_pairs:
                if form_rol.cleaned_data.get('DELETE', False):
                    continue
                if not unidad_fs.is_valid():
                    nested_valid = False
                    break
        else:
            nested_valid = False

        if form_valid and roles_valid and nested_valid:
            logger.info("[EDITAR] Todos los formsets válidos. Guardando cambios...")

            try:
                personal_instance = personal_form.save()
                logger.info("[EDITAR] Personal ID=%s actualizado", personal_instance.id)

                # 1) Guardar roles (padre) — commit=False para control fino
                asignacion_rol_formset.instance = personal_instance
                # Guardar las instancias, pero no las asociamos aún
                rol_instances = asignacion_rol_formset.save(commit=False)

                # Eliminar roles marcados para borrado
                for del_form in asignacion_rol_formset.deleted_forms:
                    if del_form.instance.pk:
                        logger.info("[EDITAR] Eliminando Rol ID=%s", del_form.instance.pk)
                        del_form.instance.delete()

                # 2) Guardar/actualizar cada rol y su nested
                all_forms = asignacion_rol_formset.forms
                all_instances = asignacion_rol_formset.save(commit=False)
                
                # Crear un mapeo de form a instancia para su fácil acceso
                form_instance_map = {form.prefix: instance for form, instance in zip(all_forms, all_instances)}

                for form_rol in asignacion_rol_formset.forms:
                    # Si el form está marcado para borrado, lo saltamos, ya fue procesado antes.
                    if form_rol.cleaned_data.get('DELETE', False):
                        continue

                    # Obtener la instancia del rol que ha sido creada o actualizada en este ciclo.
                    rol_obj = form_instance_map.get(form_rol.prefix)
                    if rol_obj:
                         rol_obj.personal = personal_instance
                         rol_obj.save()
                         logger.info("[EDITAR] Rol guardado/actualizado con ID=%s", rol_obj.id)
                    else:
                         # Si el rol ya existía y no se modificó, su instancia ya existe
                         rol_obj = form_rol.instance
                         logger.info("[EDITAR] Rol existente con ID=%s no modificado", rol_obj.id)

                    # 3) Guardar el formset anidado (unidades)
                    nested_prefix = f'{form_rol.prefix}-asignacionunidad'
                    unidad_fs_to_save = AsignacionUnidadFormSet(request.POST, request.FILES, prefix=nested_prefix, instance=rol_obj)
                    
                    if unidad_fs_to_save.is_valid():
                        unidad_fs_to_save.save(commit=False)
                        for u in unidad_fs_to_save.new_objects:
                            u.rol_personal = rol_obj
                            u.save()
                        for u in unidad_fs_to_save.changed_objects:
                            u.rol_personal = rol_obj
                            u.save()
                        
                        # Eliminar formas marcadas para borrado
                        for delf in unidad_fs_to_save.deleted_forms:
                            if delf.instance.pk:
                                delf.instance.delete()

                        logger.info("[EDITAR] Guardadas asignaciones de unidad para Rol ID=%s", rol_obj.id)
                    else:
                        logger.error("[EDITAR] Error al salvar nested formset para Rol ID=%s: %s", rol_obj.id, unidad_fs_to_save.errors)
                        transaction.set_rollback(True)
                        return JsonResponse({"success": False, "errors": {"nested_save": unidad_fs_to_save.errors}}, status=400)
                
                # 4) Guardar m2m
                try:
                    asignacion_rol_formset.save_m2m()
                except Exception:
                    logger.debug("[EDITAR] save_m2m no aplicable o falló silenciosamente")
                
                logger.info(">>> [EDITAR] Personal con ID=%s actualizado con éxito", personal_instance.id)
                return JsonResponse({"success": True, "message": "Personal actualizado con éxito.", "redirect_url": reverse("personal:lista_personal")})

            except Exception as e:
                logger.exception("[EDITAR] Excepción inesperada durante la edición: %s", str(e))
                transaction.set_rollback(True)
                return JsonResponse({"success": False, "errors": {"exception": str(e)}}, status=500)

        else:
            logger.error("[EDITAR] Falló validación de formularios.")
            nested_errors = {}
            for form_rol, unidad_fs in nested_pairs:
                if unidad_fs.errors:
                    key = getattr(form_rol.instance, 'id', form_rol.prefix)
                    nested_errors[str(key)] = unidad_fs.errors

            return JsonResponse({
                "success": False,
                "errors": {
                    "personal_form": personal_form.errors,
                    "asignacion_rol_formset": asignacion_rol_formset.errors,
                    "nested_formsets": nested_errors,
                }
            }, status=400)

    else:
        logger.info("[EDITAR] Cargando formulario inicial para editar Personal ID=%s", personal_instance.id)

        personal_form = PersonalForm(instance=personal_instance)
        asignacion_rol_formset = RolPersonalFormSet_Editar(
            instance=personal_instance,
            prefix='roles_personal'
        )

        for form_rol in asignacion_rol_formset:
            form_rol.asignacionunidad = AsignacionUnidadFormSet(
                prefix=f"{form_rol.prefix}-asignacionunidad",
                instance=form_rol.instance
            )

        asignacion_unidad_empty_form = AsignacionUnidadForm(prefix="__prefix__")

        return render(request, "gestion_personal/personal_form_container.html", {
            "personal_form": personal_form,
            "asignacion_rol_formset": asignacion_rol_formset,
            "asignacion_unidad_empty_form": asignacion_unidad_empty_form,
            "personal": personal_instance,
            "title": "Editar Personal"
        })
        
        
        
# Crear Personal Completo
@transaction.atomic
def crear_personal_completo(request):
    if request.method == "POST":
        personal_form = PersonalForm(request.POST, request.FILES)
        asignacion_rol_formset = RolPersonalFormSet(request.POST, request.FILES, prefix='roles_personal')
        
        # 🛠️ DEBUG: Muestra los datos POST entrantes
        print("🛠️ DEBUG: --- Recibiendo datos POST en crear_personal_completo ---")
        print(request.POST)

        nested_formsets = []
        for form_rol in asignacion_rol_formset.forms:
            # 🛠️ DEBUG: Muestra el prefijo del formset anidado que se va a crear
            nested_prefix = f"{form_rol.prefix}-asignacionunidad"
            print(f"🛠️ DEBUG: Creando nested formset para rol con prefijo: {nested_prefix}")
            fs = AsignacionUnidadFormSet(request.POST, request.FILES, instance=form_rol.instance, prefix=nested_prefix)
            nested_formsets.append((form_rol, fs))

        # Validación
        form_valid = personal_form.is_valid()
        roles_valid = asignacion_rol_formset.is_valid()
            
        
        # 🛠️ DEBUG: Validación de formsets anidados
        print(f"🛠️ DEBUG: Validando formsets anidados...")
        nested_valid = all(fs.is_valid() for form_rol, fs in nested_formsets if not form_rol.cleaned_data.get('DELETE', False))
        print(f"🛠️ DEBUG: Formulario personal válido: {form_valid}")
        print(f"🛠️ DEBUG: Formset de roles válido: {roles_valid}")
        print(f"🛠️ DEBUG: Formsets anidados válidos: {nested_valid}")

        if form_valid and roles_valid and nested_valid:
            try:
                personal_instance = personal_form.save()
                asignacion_rol_formset.instance = personal_instance
                rol_instances = asignacion_rol_formset.save(commit=False)

                for deleted_form in asignacion_rol_formset.deleted_forms:
                    if deleted_form.instance.pk:
                        deleted_form.instance.delete()

                for form_rol, rol_obj in zip(asignacion_rol_formset.forms, rol_instances):
                    if form_rol.cleaned_data.get('DELETE', False):
                        continue
                    rol_obj.personal = personal_instance
                    rol_obj.save()

                    # Guardar unidades
                    nested_prefix = f"{form_rol.prefix}-asignacionunidad"
                    unidad_fs = AsignacionUnidadFormSet(request.POST, request.FILES, instance=rol_obj, prefix=nested_prefix)
                    
                    # 🛠️ DEBUG: Muestra si el formset de unidad es válido antes de guardar
                    if not unidad_fs.is_valid():
                        print(f"🛠️ DEBUG: ERROR - Formset de unidad no válido para rol {rol_obj.pk} con prefijo {nested_prefix}. Errores:")
                        print(unidad_fs.errors)
                        # Opcional: Levantar una excepción para abortar la transacción
                        raise Exception(f"Error de validación en formset de unidad para rol {rol_obj.pk}")

                    for unidad in unidad_fs.save(commit=False):
                        unidad.rol_personal = rol_obj
                        unidad.save()
                    for delf in unidad_fs.deleted_forms:
                        if delf.instance.pk:
                            delf.instance.delete()
                
                try:
                    asignacion_rol_formset.save_m2m()
                except Exception:
                    pass

                print("✅ Personal y roles guardados exitosamente.")
                return JsonResponse({"success": True, "message": "Personal creado con éxito.", "redirect_url": reverse("personal:lista_personal")})
            except Exception as e:
                transaction.set_rollback(True)
                print(f"❌ ERROR EN TRANSACCIÓN: {e}")
                return JsonResponse({"success": False, "errors": {"exception": str(e)}}, status=500)
        else:
            nested_errors = {form_rol.prefix: fs.errors for form_rol, fs in nested_formsets if fs.errors}
            # 🛠️ DEBUG: Muestra los errores de todos los formsets
            print("❌ ERROR DE VALIDACIÓN:")
            print(f"Personal Form Errors: {personal_form.errors}")
            print(f"Rol Formset Errors: {asignacion_rol_formset.errors}")
            print(f"Nested Formsets Errors: {nested_errors}")
            return JsonResponse({
                "success": False,
                "errors": {
                    "personal_form": personal_form.errors,
                    "asignacion_rol_formset": asignacion_rol_formset.errors,
                    "nested_formsets": nested_errors
                }
            }, status=400)
    else: # GET
        personal_form = PersonalForm()
        asignacion_rol_formset = RolPersonalFormSet(prefix='roles_personal')
        for form_rol in asignacion_rol_formset:
            form_rol.asignacionunidad = AsignacionUnidadFormSet(prefix=f"{form_rol.prefix}-asignacionunidad", instance=form_rol.instance)
        asignacion_unidad_empty_form = AsignacionUnidadForm(prefix="__prefix__")

        return render(request, "gestion_personal/personal_form_container.html", {
            "personal_form": personal_form,
            "asignacion_rol_formset": asignacion_rol_formset,
            "asignacion_unidad_empty_form": asignacion_unidad_empty_form,
            "personal": None,
            "title": "Crear Personal"
        })

# ----------------------------------------------------------------------------------------------------------------------
# Editar Personal Completo
# ----------------------------------------------------------------------------------------------------------------------
@transaction.atomic
def editar_personal_completo(request, pk):
    personal_instance = get_object_or_404(Personal, pk=pk)
    RolPersonalFormSet_Editar = inlineformset_factory(Personal, RolPersonal, form=RolPersonalForm, extra=0, can_delete=True)
    
    # 🌟 CORRECCIÓN CRUCIAL y DEBUG: Siempre genera el empty form para la plantilla
    asignacion_unidad_empty_form = AsignacionUnidadFormSet(prefix='__prefix__-asignacionunidad').empty_form
    print(f"🛠️ DEBUG: Generando formset vacío para unidades con prefijo: {asignacion_unidad_empty_form.prefix}")

    if request.method == "POST":
        personal_form = PersonalForm(request.POST, request.FILES, instance=personal_instance)
        asignacion_rol_formset = RolPersonalFormSet_Editar(request.POST, request.FILES, instance=personal_instance, prefix='roles_personal')
        
        # 🛠️ DEBUG: Muestra los datos POST entrantes
        print("🛠️ DEBUG: --- Recibiendo datos POST en editar_personal_completo ---")
        print(request.POST)

        nested_pairs = [(form_rol, AsignacionUnidadFormSet(request.POST, request.FILES, instance=form_rol.instance, prefix=f"{form_rol.prefix}-asignacionunidad")) 
                        for form_rol in asignacion_rol_formset.forms]

        form_valid = personal_form.is_valid()
        roles_valid = asignacion_rol_formset.is_valid()
        nested_valid = all(fs.is_valid() for form_rol, fs in nested_pairs if not form_rol.cleaned_data.get('DELETE', False))

        # 🛠️ DEBUG: Muestra los resultados de la validación
        print(f"🛠️ DEBUG: Formulario personal válido: {form_valid}")
        print(f"🛠️ DEBUG: Formset de roles válido: {roles_valid}")
        print(f"🛠️ DEBUG: Formsets anidados válidos: {nested_valid}")

        if form_valid and roles_valid and nested_valid:
            try:
                personal_instance = personal_form.save()
                asignacion_rol_formset.instance = personal_instance
                rol_instances = asignacion_rol_formset.save(commit=False)

                for deleted_form in asignacion_rol_formset.deleted_forms:
                    if deleted_form.instance.pk:
                        deleted_form.instance.delete()

                form_instance_map = {form.prefix: instance for form, instance in zip(asignacion_rol_formset.forms, rol_instances)}

                for form_rol in asignacion_rol_formset.forms:
                    if form_rol.cleaned_data.get('DELETE', False):
                        continue
                    rol_obj = form_instance_map.get(form_rol.prefix) or form_rol.instance
                    rol_obj.personal = personal_instance
                    rol_obj.save()

                    unidad_fs = AsignacionUnidadFormSet(request.POST, request.FILES, instance=rol_obj, prefix=f"{form_rol.prefix}-asignacionunidad")
                    
                    if not unidad_fs.is_valid():
                        print(f"🛠️ DEBUG: ERROR - Formset de unidad no válido para rol {rol_obj.pk} con prefijo {unidad_fs.prefix}. Errores:")
                        print(unidad_fs.errors)
                        raise Exception(f"Error de validación en formset de unidad para rol {rol_obj.pk}")

                    for unidad in unidad_fs.save(commit=False):
                        unidad.rol_personal = rol_obj
                        unidad.save()
                    for delf in unidad_fs.deleted_forms:
                        if delf.instance.pk:
                            delf.instance.delete()
                            
                try:
                    asignacion_rol_formset.save_m2m()
                except Exception:
                    pass

                print("✅ Personal y roles actualizados exitosamente.")
                return JsonResponse({"success": True, "message": "Personal actualizado con éxito.", "redirect_url": reverse("personal:lista_personal")})
            except Exception as e:
                transaction.set_rollback(True)
                print(f"❌ ERROR EN TRANSACCIÓN: {e}")
                return JsonResponse({"success": False, "errors": {"exception": str(e)}}, status=500)
        else:
            nested_errors = {form_rol.prefix: fs.errors for form_rol, fs in nested_pairs if fs.errors}
            # 🛠️ DEBUG: Muestra los errores de todos los formsets
            print("❌ ERROR DE VALIDACIÓN:")
            print(f"Personal Form Errors: {personal_form.errors}")
            print(f"Rol Formset Errors: {asignacion_rol_formset.errors}")
            print(f"Nested Formsets Errors: {nested_errors}")
            return JsonResponse({
                "success": False,
                "errors": {
                    "personal_form": personal_form.errors,
                    "asignacion_rol_formset": asignacion_rol_formset.errors,
                    "nested_formsets": nested_errors
                }
            }, status=400)
    else: # GET
        personal_form = PersonalForm(instance=personal_instance)
        asignacion_rol_formset = RolPersonalFormSet_Editar(instance=personal_instance, prefix='roles_personal')
        for form_rol in asignacion_rol_formset:
            form_rol.asignacionunidad = AsignacionUnidadFormSet(prefix=f"{form_rol.prefix}-asignacionunidad", instance=form_rol.instance)
        
        return render(request, "gestion_personal/personal_form_container.html", {
            "personal_form": personal_form,
            "asignacion_rol_formset": asignacion_rol_formset,
            "asignacion_unidad_empty_form": asignacion_unidad_empty_form,
            "personal": personal_instance,
            "title": "Editar Personal"
        })

            
def eliminar_personal(request, pk):
    """
    Vista para eliminar un registro de personal.
    Se ha corregido la condición para usar 'request.method == POST' en lugar de 'request.is_ajax()'.
    """
    if request.method == 'POST':
        try:
            personal = get_object_or_404(Personal, pk=pk)
            personal.delete()
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)

def crear_titulo_modal_ajax(request):
    form = TituloForm()
    return render(request, 'gestion_personal/titulo_form_fields.html', {
        'form': form,
        'save_url': reverse('personal:guardar_titulo_ajax') # Pasa la URL para el action del form
    })
    
def guardar_titulo_ajax(request):
    if request.method == 'POST':
        form = TituloForm(request.POST, request.FILES)
        if form.is_valid():
            nuevo_titulo = form.save()
            return JsonResponse({
                'success': True,
                'id': nuevo_titulo.id,
                'nombre': str(nuevo_titulo)
            })
        else:
            # Renderiza el formulario con los errores y lo devuelve como HTML
            html_form = render_to_string('gestion_personal/titulo_form_fields.html', {'form': form, 'save_url': reverse('personal:guardar_titulo_ajax')}, request=request)
            return JsonResponse({'success': False, 'html': html_form})
    # Considera devolver un error si no es POST
    return JsonResponse({'success': False, 'message': 'Método no permitido'}, status=405)


def get_units_by_type_ajax(request):
    """
    Retorna unidades filtradas por tipo para el select dinámico.
    """
    unit_type = request.GET.get('unit_type', None)
    rol_tipo = request.GET.get('rol_tipo', None) # Se recibe el tipo de rol para un futuro uso si es necesario
    units_data = []
    queryset = None

    if unit_type == 'SECRETARIA':
        queryset = Secretaria.objects.all()
        model_name = "Secretaría"
    elif unit_type == 'DIRECCION':
        queryset = Direccion.objects.all()
        model_name = "Dirección"
    elif unit_type == 'DEPARTAMENTO':
        queryset = Departamento.objects.all()
        model_name = "Departamento"
    elif unit_type == 'INSTITUTO':
        queryset = InstitutoInvestigacion.objects.all()
        model_name = "Instituto de Investigación"

    if queryset:
        for unit in queryset:
            units_data.append({'id': unit.id, 'nombre': unit.nombre})
    
    return JsonResponse({'units': units_data})


def download_personal_pdf(request, pk):
    """
    Generates a PDF file for a single Personal object.
    
    This view renders a dedicated HTML template, which is then converted
    into a PDF document using WeasyPrint. This avoids client-side issues
    like formatting and browser limitations.
    """
    personal = get_object_or_404(Personal, pk=pk)

    # Render a separate template designed specifically for PDF output
    html_string = render_to_string('gestion_personal/personal_detail_pdf.html', {'personal': personal})

    # Create the HTML and CSS objects for WeasyPrint
    html = HTML(string=html_string, base_url=request.build_absolute_uri())
    
    # Generate the PDF file
    pdf_file = html.write_pdf(stylesheets=[
        CSS(string='''
            /* Add any custom CSS here for the PDF layout */
            body { font-family: sans-serif; }
            .section-title { color: #004d99; border-bottom: 2px solid #ccc; padding-bottom: 5px; margin-top: 20px; }
            .detail-item { margin-bottom: 5px; }
            .card-body { padding: 20px; }
            p { margin-bottom: 0.5rem; }
        ''')
    ])

    # Create the HTTP response with the PDF as an attachment
    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="detalle_personal_{personal.dni}.pdf"'
    
    return response

def download_personal_list_pdf(request):
    """
    Vista que recibe los parámetros de filtro, los aplica al queryset,
    y genera un archivo PDF ordenado por estamento utilizando WeasyPrint.
    """
    # Recoge los parámetros de la URL
    search_text = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status', 'all')
    estamento_filter = request.GET.get('estamento', 'all')
    unidad_filter = request.GET.get('unidad', 'all')

    personal_query = Personal.objects.all().prefetch_related(
        'roles_personal__asignaciones_unidad'
    ).distinct()

    # Aplica los filtros
    if search_text:
        personal_query = personal_query.filter(
            Q(nombre__icontains=search_text) |
            Q(apellido__icontains=search_text) |
            Q(dni__icontains=search_text) |
            Q(numero_legajo__icontains=search_text)
        )
    
    if status_filter != 'all':
        personal_query = personal_query.filter(situacion_activa__iexact=status_filter)

    # 1. CORRECCIÓN: Filtro de estamento
    # El campo en el modelo es 'tipo_rol', no 'estamento'.
    if estamento_filter != 'all':
        personal_query = personal_query.filter(
            roles_personal__tipo_rol__iexact=estamento_filter
        )
    
    # 2. CORRECCIÓN: Filtro de unidad
    # El filtro debe usar el campo 'unidad_id' para filtrar por el ID de la unidad
    if unidad_filter != 'all':
        personal_query = personal_query.filter(
            roles_personal__asignaciones_unidad__unidad_id=unidad_filter
        )

    # Ordena la lista por estamento (Docentes, Nodocentes, Becarios) y luego por apellido
    personal_query = personal_query.order_by(
        Case(
            When(roles_personal__tipo_rol='DOCENTE', then=Value(1)),
            When(roles_personal__tipo_rol='NODOCENTE', then=Value(2)),
            When(roles_personal__tipo_rol='BECARIO', then=Value(3)),
            default=Value(4),
            output_field=IntegerField(),
        ),
        'apellido', 'nombre'
    ).distinct()
    
    # Preparar el contexto para la plantilla PDF
    context = {'personal_list': personal_query}
    template = get_template('gestion_personal/personal_list_pdf.html')
    html = template.render(context)

    # Generar el PDF utilizando WeasyPrint
    pdf_file = HTML(string=html).write_pdf()

    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="lista_personal_filtrada.pdf"'
    
    return response



