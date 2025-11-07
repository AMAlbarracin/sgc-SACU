# 00-SACU-FI/gestion_personal/forms.py
from django import forms
from django.forms import formset_factory
from django.urls import reverse_lazy
from django.views.generic.edit import FormView

from django.forms.widgets import DateInput, Select
from django.contrib.contenttypes.models import ContentType
from django.forms import inlineformset_factory
from django.forms import Textarea, HiddenInput
from core.models import Usuario
from .models import (
    Personal, RolPersonal, AsignacionUnidad, 
    Titulo, NivelEducativo,)
from gestion_organizacion.models import Secretaria, Direccion, Departamento, InstitutoInvestigacion
from gestion_documental.models import Documento

# Crispy Forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Fieldset, Field, Div, ButtonHolder, HTML


# --- Formularios Auxiliares ---
class NivelEducativoForm(forms.ModelForm):
    class Meta:
        model = NivelEducativo
        fields = '__all__'
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Field('nombre', css_class='form-control'),
            Field('descripcion', css_class='form-control'),
            Submit('submit', 'Guardar', css_class='btn btn-success mt-3')
        )
        self.helper.form_tag = False # Para que el form helper no cree la etiqueta <form>


class TituloForm(forms.ModelForm):
    class Meta:
        model = Titulo
        fields = ['nombre', 'nivel_educativo', 'institucion_otorgante', 'fecha_obtencion']
        widgets = {
            'fecha_obtencion': DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'nivel_educativo': Select(attrs={'class': 'form-control select2'}),
            
        }
        labels = {
            'nombre': 'Nombre del Título',
            'nivel_educativo': 'Nivel Educativo',
            'institucion_otorgante': 'Institución Otorgante',
            'fecha_obtencion': 'Fecha de Obtención',
            
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('nombre', css_class='form-group col-md-6 mb-0'),
                Column('nivel_educativo', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('institucion_otorgante', css_class='form-group col-md-6 mb-0'),
                Column('fecha_obtencion', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            
            Submit('submit', 'Guardar Título', css_class='btn btn-success mt-3')
        )
        self.helper.form_tag = False


# --- FORMULARIO PRINCIPAL: PersonalForm ---
class PersonalForm(forms.ModelForm):    
    class Meta:
        model = Personal
        fields = [
            'usuario', 
            'numero_legajo', 'nombre', 'apellido', 'dni', 'fecha_ingreso',
            'fecha_nacimiento', 'sexo', 'estado_civil', 'direccion',
            'telefono', 'email_personal', 'situacion_activa',
            'fecha_baja', 'razon_baja', 'titulos_obtenidos'
        ]
        widgets = {
            
            'fecha_nacimiento': DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'fecha_ingreso': DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'fecha_baja': DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'usuario': Select(attrs={'class': 'form-control select2'}),
            'sexo': Select(attrs={'class': 'form-control select2'}),
            'estado_civil': Select(attrs={'class': 'form-control select2'}),
            'situacion_activa': Select(attrs={'class': 'form-control select2', 'id': 'tipo_situacion_actual'}),
            'direccion': Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'razon_baja': Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'titulos_obtenidos': forms.SelectMultiple(attrs={'class': 'select2'})
        }
        
    
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_id = 'personal-main-form' # ID para el formulario principal
        self.helper.form_method = 'post'       
        # ¡IMPORTANTE! Evita que Crispy Forms genere la etiqueta <form>
        self.helper.form_tag = False
        
        self.helper.layout = Layout(
            Div(
                HTML('<h5 class="card-title text-info mb-4">Datos Personales</h5>'),
                Field('usuario'),
                Field('numero_legajo'),
                Field('nombre'),
                Field('apellido'),
                Field('dni'),
                Field('fecha_ingreso'),
                Field('fecha_nacimiento'),
                Field('sexo'),
                Field('estado_civil'),
                Field('direccion'),
                Field('telefono'),
                Field('email_personal'),
                Field('situacion_activa'),
                Div(
                    Field('fecha_baja'),
                    Field('razon_baja'),
                    css_class= 'baja-group d-none'
                ),
                
                Div(
                    Div(
                        Field('titulos_obtenidos', css_class='select2-multi'), 
                        ButtonHolder(
                            HTML('<button type="button" class="btn btn-sm btn-outline-success ms-2" data-bs-toggle="modal" data-bs-target="#addTituloModal"><i class="fas fa-plus"></i> Agregar Título</button>')
                        ),
                        css_class='d-flex align-items-end'
                    ),
                    css_class='mb-3'
                ),                
                HTML('<hr><h3>Roles</h3>'),                                            
                
                css_class='p-3'
                
            )
        )
    

    
# --- FORMULARIO DE ASIGNACIÓN DE ROL: RolPersonalForm ---
class RolPersonalForm(forms.ModelForm):
   
    tipo_rol = forms.ChoiceField(
        choices=RolPersonal.TIPO_ROL_CHOICES, 
        label="Tipo de Rol (Categoría)",
        widget=forms.Select(attrs={'class': 'form-control select2 rol-tipo-selector'})
    )

    class Meta:
        model = RolPersonal 
        exclude = ('personal',)
        fields = [
            'tipo_rol',
            'resolucion_designacion', 'nro_expediente_designacion', 'fecha_designacion',
            'categoria_docente', 'dedicacion_cargo', 'caracter_cargo',
            'horas_docencia', 'horas_investigacion', 'horas_extension', 'horas_gestion',
            'categoria_nodocente', 'categoria_agrupamiento',
            'tipo_beca', 'organismo_otorgante', 'fecha_inicio_beca', 'fecha_fin_beca', 'horas_dedicacion_semanal',            
        ]
        
        widgets = {
            'fecha_designacion': forms.DateInput(attrs={'type': 'date'}),
            'tipo_rol': forms.Select(attrs={'class': 'rol-tipo-selector'}), 
             
        }

    def __init__(self, *args, **kwargs):
        content_type_id = kwargs.pop('content_type_id', None)        
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.disable_csrf = True       
        
            
        # Obtenemos el ID del objeto actual si existe, de lo contrario es None.
        rol_personal_id = self.instance.pk if self.instance else None
        
        # 3. GENERAMOS el HTML del botón DINÁMICAMENTE usando una f-string.
        
        adjunto_button_html = f'''
        <button type="button" class="btn btn-sm btn-outline-info ms-2 btn-add-adjunto" 
            data-bs-toggle="modal" 
            data-bs-target="#uploadAdjuntoModal" 
            data-content-type-id="{ content_type_id }" 
            data-object-id="{ rol_personal_id }"
            data-target-field="#id_{self.prefix}-resolucion_designacion">
            <i class="fas fa-upload"></i> Subir Adjuntos 
        </button>
        '''
        
        # 2. Preparamos los valores iniciales para el nuevo campo
        # Si ya existe una resolución, mostramos su título y su ID
        adjunto_inicial = self.instance.resolucion_designacion
        valor_inicial_display = 'Ningún archivo adjunto'
        valor_inicial_input = ''

        if adjunto_inicial:
            valor_inicial_display = f"{adjunto_inicial.titulo} (ID: {adjunto_inicial.pk})"
            valor_inicial_input = adjunto_inicial.pk
        
        self.helper.layout = Layout(
            Div( 
                HTML('''
                <div class="d-flex justify-content-between align-items-center">
                    <h6>Rol <span class="form-counter"></span></h6>
                    <button type="button" class="btn btn-sm btn-outline-danger remove-item-formset">
                        <i class="fas fa-trash"></i> Eliminar
                    </button>
                </div>
                <hr>
                '''),

                Field('tipo_rol'),
                # Campo de resolución con botón para abrir modal de Archivo Adjunto y Documento
                Div(
                    HTML('<small class="form-text text-muted mb-2">Cargar y subir aquí el PDF de la resolución.</small>'),
                    Div(
                        HTML(f'''
                            <div class="input-group" style="max-width: 400px;">
                                <input type="hidden" id="id_{self.prefix}-resolucion_designacion" name="{self.prefix}-resolucion_designacion" value="{valor_inicial_input}">
                                <span id="id_{self.prefix}-resolucion_designacion_display" class="form-control rounded px-3 py-2 flex-grow-1 text-truncate" title="{valor_inicial_display}">
                                    {valor_inicial_display}
                                </span>
                                <button id="btn-remove-adjunto-{self.prefix}" type="button" class="btn btn-outline-danger btn-remove-adjunto">
                                    <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" class="bi bi-x-circle-fill" viewBox="0 0 16 16">
                                      <path d="M16 8A8 8 0 1 1 0 8a8 8 0 0 1 16 0zM5.354 4.646a.5.5 0 1 0-.708.708L7.293 8l-2.647 2.646a.5.5 0 0 0 .708.708L8 8.707l2.646 2.647a.5.5 0 0 0 .708-.708L8.707 8l2.647-2.646a.5.5 0 0 0-.708-.708L8 7.293 5.354 4.646z"/>
                                    </svg>
                                </button>
                            </div>
                        '''), 
                        ButtonHolder(
                            HTML(adjunto_button_html),  
                                                                               
                        ),
                        css_class='d-flex align-items-end'
                    ),
                    css_class='mb-3 adjunto-field-group'
                ),
                Field('nro_expediente_designacion'),
                Field('fecha_designacion'),

                Div( # Grupo Docente
                    HTML('<h6 class="mt-3 docente-header-group">Detalles de Rol Docente</h6>'),
                    Field('categoria_docente'),
                    Field('dedicacion_cargo'),
                    Field('caracter_cargo'),
                    Field('horas_docencia'),
                    Field('horas_investigacion'),
                    Field('horas_extension'),
                    Field('horas_gestion'),
                    css_class='docente-group'
                ),
                
                Div( # Grupo No Docente
                    HTML('<h6 class="mt-3 nodocente-header-group">Detalles de Rol No Docente</h6>'),
                    Field('categoria_nodocente'),
                    Field('categoria_agrupamiento'),
                    css_class='nodocente-group'
                ),
                Div( # Grupo Becario
                    HTML('<h6 class="mt-3 becario-header-group">Detalles de Rol Becario</h6>'),
                    Field('tipo_beca'),
                    Field('organismo_otorgante'),
                    Field('fecha_inicio_beca'),
                    Field('fecha_fin_beca'),
                    Field('horas_dedicacion_semanal'),
                    css_class='becario-group'
                ),
                
                Field('id', type="hidden"),
                
                *([Div(
                    Field('DELETE', css_class="form-check-input"),
                    HTML(f'<label for="id_{self.prefix}-DELETE" class="form-check-label">Eliminar Rol</label>'),
                    css_class="mb-3 form-check")
                  ]if 'DELETE' in self.fields else []
                 ),
                
                Field('personal', type="hidden"),

                
               
                
                css_class='formset-row border rounded p-3 mb-3'
            )
        )
        
    

# --- RolPersonalFormSet (para usar en la vista) ---
RolPersonalFormSet = inlineformset_factory(
    Personal,
    RolPersonal,
    form=RolPersonalForm,
    extra=1, # 1 formulario de rol por defecto
    can_delete=True,
)


RolPersonalFormSet_Editar = inlineformset_factory(
        Personal, RolPersonal, form=RolPersonalForm, extra=0, can_delete=True
    )

# --- FORMULARIO PARA ASIGNACIÓN A UNIDADES ---
class AsignacionUnidadForm(forms.ModelForm):
    
    # ========================================
    # Determinar queryset correcto para unidad_seleccionada
    # ========================================
    model_map = {
        'SECRETARIA': Secretaria,
        'DIRECCION': Direccion,
        'DEPARTAMENTO': Departamento,
        'INSTITUTO': InstitutoInvestigacion
    }
    
    
    tipo_unidad = forms.ChoiceField(
        choices=[('', '--- Seleccione un tipo de unidad ---')] + list(AsignacionUnidad.TIPO_UNIDAD_CHOICES), 
        label="Tipo de Unidad",
        required=False, 
        widget=forms.Select(attrs={'class': 'form-select select2 unidad-tipo-selector'}) # Clase para JS
    )   
    
    # unidad_seleccionada es el campo no-modelo para el Select2 dinámico
    unidad_seleccionada = forms.ModelChoiceField(
        queryset=Secretaria.objects.none(), 
        required=False, 
        label="Unidad Específica",
        widget=forms.Select(attrs={'class': 'select2 unidad-seleccionada-selector'}), # Clase para Select2
        help_text="Seleccione la unidad específica (Dirección, Departamento, Instituto, etc.)."
    )

    class Meta:
        model = AsignacionUnidad
        exclude = ('content_type', 'tipo_rol')
        fields = [
            'tipo_unidad',   
            'unidad_seleccionada',         
            'fecha_desde',
            'fecha_hasta',           
        ]
        widgets = {            
            'fecha_desde': forms.DateInput(attrs={'type': 'date'}),
            'fecha_hasta': forms.DateInput(attrs={'type': 'date'}),                       
        }       

    def __init__(self, *args, **kwargs):        
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.disable_csrf = True
        
        print(f"[DEBUG INIT] prefix={self.prefix}, instance.pk={getattr(self.instance, 'pk', None)}")

        # === CORRECCIÓN CLAVE: Lógica para modo de edición ===
        # Si el formulario está ligado a una instancia (es modo de edición)
        if self.instance and self.instance.pk:
            # Si existe una unidad asignada a la instancia...
            if getattr(self.instance, 'unidad_objeto', None):
                model_class = self.instance.unidad_objeto.__class__
                # Establece el queryset con todas las unidades del tipo correcto
                self.fields['unidad_seleccionada'].queryset = model_class.objects.all()
                # Establece el valor inicial del campo
                self.fields['unidad_seleccionada'].initial = self.instance.unidad_objeto
                # Establece el valor inicial del campo tipo_unidad
                self.fields['tipo_unidad'].initial = self.instance.tipo_unidad
            # Si no hay una unidad asignada, asegúrate de que el queryset no esté vacío
            else:
                self.fields['unidad_seleccionada'].queryset = Secretaria.objects.all()
        elif self.data:
            # Esta es la lógica para el POST, la mantenemos como la tenías
            tipo = self.data.get(self.add_prefix('tipo_unidad'))
            unidad_val = self.data.get(self.add_prefix('unidad_seleccionada'))

            if tipo:
                model_class = self.model_map.get(tipo)
                if model_class:
                    self.fields['unidad_seleccionada'].queryset = model_class.objects.all()
                else:
                    self.fields['unidad_seleccionada'].queryset = Secretaria.objects.none()
            elif unidad_val:  
                self.fields['unidad_seleccionada'].queryset = (
                    Secretaria.objects.all() |
                    Direccion.objects.all() |
                    Departamento.objects.all() |
                    InstitutoInvestigacion.objects.all()
                )
            else:
                self.fields['unidad_seleccionada'].queryset = Secretaria.objects.none()

        # -------------------------------
        # Layout con crispy_forms
        # -------------------------------
        self.helper.layout = Layout(
            Div( # Este Div será la envoltura para cada formulario de unidad
                HTML('''
                <div class="d-flex justify-content-between align-items-center">
                    <h6>Asignación Unidad <span class="form-counter-unidad"></span></h6>
                    <button type="button" class="btn btn-sm btn-outline-danger remove-item-formset-unidad">
                        <i class="fas fa-trash"></i> Eliminar
                    </button>
                </div>
                <hr>
                '''),
                Field('tipo_unidad'),
                Field('unidad_seleccionada'),
                Field('fecha_desde'),
                Field('fecha_hasta'),               
                #Field('id', type="hidden"),   
                *([
                    Div(
                    Field('DELETE', css_class="form-check-input"),
                    HTML(f'<label for="id_{self.prefix}-DELETE" class="form-check-label">Eliminar Asignación a Unidad</label>'),
                    css_class="mb-3 form-check")
                ]if 'DELETE' in self.fields else []),                           
                
                #Field('tipo_rol', type="hidden"), # Este campo se pasa desde el padre para la lógica GFK
                css_class='formset-row-unidad border rounded p-3 mb-3' # Clase para la envoltura de cada formulario de unidad
            )
        )
        
    def is_empty_form(self):
        """
        Determina si el formulario está "vacío" (se debe ignorar en el formset).
        Se considera vacío si no tiene tipo_unidad, ni unidad_seleccionada, ni fechas, y no tiene id.
        """
        # Usar cleaned_data no es seguro porque aún no existe; revisamos self.data (POST) y self.initial/instance.
        try:
            # Si vino con ID -> no es vacío (es edición)
            if self.instance and getattr(self.instance, 'pk', None):
                return False
            # Recojo valores del POST de forma segura:
            tipo = self.data.get(self.add_prefix('tipo_unidad')) if self.data else None
            unidad = self.data.get(self.add_prefix('unidad_seleccionada')) if self.data else None
            fecha_desde = self.data.get(self.add_prefix('fecha_desde')) if self.data else None
            fecha_hasta = self.data.get(self.add_prefix('fecha_hasta')) if self.data else None

            empty = (not tipo and not unidad and not fecha_desde and not fecha_hasta)
            print(f"[DEBUG EMPTY CHECK] prefix={self.prefix} empty={empty} (tipo={tipo}, unidad={unidad})")
            return empty
        except Exception as e:
            print(f"[DEBUG EMPTY CHECK] Excepción al determinar is_empty_form: {e}")
            return False  # por seguridad no lo marque vacío

    def clean(self):
        cleaned_data = super().clean()

        if self.is_empty_form():
            print(f"[DEBUG CLEAN] prefix={self.prefix} -> formulario vacío, se ignora validación adicional.")
            return {}

        tipo_unidad = cleaned_data.get('tipo_unidad')
        unidad_obj = cleaned_data.get('unidad_seleccionada')

        print(f"[DEBUG CLEAN] prefix={self.prefix} tipo_unidad={tipo_unidad}, unidad_obj={unidad_obj}")

        # Validaciones normales
        if tipo_unidad and not unidad_obj:
            self.add_error('unidad_seleccionada', "Debe seleccionar una unidad específica.")
        if unidad_obj and not tipo_unidad:
            self.add_error('tipo_unidad', "Debe seleccionar un tipo de unidad.")

        # Solo si ambos están presentes, setear content_type y unidad_id
        if tipo_unidad and unidad_obj:
            cleaned_data['content_type'] = ContentType.objects.get_for_model(unidad_obj)
            cleaned_data['unidad_id'] = unidad_obj.pk
            print(f"[DEBUG CLEAN] prefix={self.prefix} set content_type={cleaned_data['content_type']}, unidad_id={cleaned_data['unidad_id']}")

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)

        # Si formulario vacío -> no guardamos nada (llamado normalmente desde formset.save(commit=False) que ignorará)
        if self.is_empty_form():
            print(f"[DEBUG SAVE] prefix={self.prefix} -> formulario vacío, no se guarda instancia.")
            return instance

        unidad_obj = self.cleaned_data.get('unidad_seleccionada')
        tipo_unidad_selected = self.cleaned_data.get('tipo_unidad')

        if unidad_obj:
            target_model = self.model_map.get(tipo_unidad_selected)
            if target_model:
                instance.content_type = ContentType.objects.get_for_model(target_model)
                instance.unidad_id = unidad_obj.pk
                print(f"[DEBUG SAVE] prefix={self.prefix} content_type set a {target_model.__name__}, unidad_id={unidad_obj.pk}")
        else:
            instance.content_type = None
            instance.unidad_id = None

        if commit:
            instance.save()
        return instance


# --- AsignacionUnidadFormSet (para usar en la vista) ---
AsignacionUnidadFormSet = inlineformset_factory(
    RolPersonal, # Modelo padre (el que tiene la ForeignKey)
    AsignacionUnidad,
    form=AsignacionUnidadForm,
    extra=0, # Importante: 0 para que JavaScript añada los nuevos
    can_delete=True,
)



