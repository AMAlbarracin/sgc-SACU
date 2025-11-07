# gestion_procesos/forms.py
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Submit, Row, Column, HTML
from django.forms.widgets import Select
from .models import Proceso, SubProceso, Funcion
from django.core.exceptions import ValidationError

class ProcesoForm(forms.ModelForm):
    class Meta:
        model = Proceso
        fields = [
            'codigo', 'nombre', 'descripcion', 'responsable_proceso',
            'secretaria_responsable', 'instituto_responsable',
            'direccion_responsable', 'departamento_responsable'
        ]
        labels = {
            'codigo': 'Código del Proceso',
            'nombre': 'Nombre del Proceso',
            'descripcion': 'Descripción del Proceso',
            'responsable_proceso': 'Responsable del Proceso',
            'secretaria_responsable': 'Secretaría Responsable',
            'instituto_responsable': 'Instituto Responsable',
            'direccion_responsable': 'Dirección Responsable',
            'departamento_responsable': 'Departamento Responsable',
        }
        widgets = {
            'responsable_proceso': Select(attrs={'class': 'form-control select2'}),
            'secretaria_responsable': Select(attrs={'class': 'form-control select2'}),
            'instituto_responsable': Select(attrs={'class': 'form-control select2'}),
            'direccion_responsable': Select(attrs={'class': 'form-control select2'}),
            'departamento_responsable': Select(attrs={'class': 'form-control select2'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('codigo', css_class='form-group col-md-4 mb-0'),
                Column('nombre', css_class='form-group col-md-8 mb-0'),
                css_class='form-row'
            ),
            Field('descripcion'),
            Field('responsable_proceso'),
            HTML('<h6 class="mt-3 mb-2">Unidad Organizativa Responsable (Seleccionar solo una)</h6>'),
            Row(
                Column('secretaria_responsable', css_class='form-group col-md-6 mb-0'),
                Column('instituto_responsable', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('direccion_responsable', css_class='form-group col-md-6 mb-0'),
                Column('departamento_responsable', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
        )
        self.helper.form_tag = False

    def clean(self):
        cleaned_data = super().clean()
        # Replicar la validación del modelo en el formulario para una mejor UX
        assigned_units = [
            cleaned_data.get('secretaria_responsable'),
            cleaned_data.get('direccion_responsable'),
            cleaned_data.get('departamento_responsable'),
            cleaned_data.get('instituto_responsable')
        ]
        assigned_count = sum(1 for unit in assigned_units if unit is not None)

        if assigned_count > 1:
            raise ValidationError("Un Proceso solo puede estar asignado a una única unidad organizativa responsable (Secretaría, Dirección, Departamento o Instituto).")
        if assigned_count == 0:
            raise ValidationError("Un Proceso debe estar asignado al menos a una unidad organizativa responsable.")
        return cleaned_data


class SubProcesoForm(forms.ModelForm):
    class Meta:
        model = SubProceso
        fields = ['proceso_padre', 'codigo', 'nombre', 'descripcion']
        labels = {
            'proceso_padre': 'Proceso Padre',
            'codigo': 'Código del Subproceso',
            'nombre': 'Nombre del Subproceso',
            'descripcion': 'Descripción del Subproceso',
        }
        widgets = {
            'proceso_padre': Select(attrs={'class': 'form-control select2'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Field('proceso_padre'),
            Row(
                Column('codigo', css_class='form-group col-md-4 mb-0'),
                Column('nombre', css_class='form-group col-md-8 mb-0'),
                css_class='form-row'
            ),
            Field('descripcion'),
        )
        self.helper.form_tag = False
        # --- NUEVA MODIFICACIÓN: Añadir help_text para verificación ---
        self.fields['nombre'].help_text = "Ingrese un nombre único para el subproceso (Verificación de carga)."
        # --- FIN NUEVA MODIFICACIÓN ---


class FuncionForm(forms.ModelForm):
    # Añadimos un campo 'proceso_selector' que no está en el modelo,
    # para permitir la selección encadenada Proceso -> Subproceso.
    # Este campo será solo para la UI y no se guardará en la base de datos.
    proceso_selector = forms.ModelChoiceField(
        queryset=Proceso.objects.all(),
        required=False,
        label="Seleccionar Proceso (para filtrar Subprocesos)",
        widget=Select(attrs={'class': 'form-control select2'})
    )

    class Meta:
        model = Funcion
        fields = ['subproceso_padre', 'nombre', 'descripcion', 'responsable_funcion']
        labels = {
            'subproceso_padre': 'Subproceso Padre',
            'nombre': 'Nombre de la Función',
            'descripcion': 'Descripción de la Función',
            'responsable_funcion': 'Responsable de la Función',
        }
        widgets = {
            'subproceso_padre': Select(attrs={'class': 'form-control select2'}),
            'responsable_funcion': Select(attrs={'class': 'form-control select2'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            HTML('<p class="text-muted small">Selecciona un proceso primero para filtrar los subprocesos disponibles.</p>'),
            Field('proceso_selector'), # Este campo va primero ahora
            Field('subproceso_padre'), # Y este le sigue
            Field('nombre'),
            Field('descripcion'),
            Field('responsable_funcion'),
        )
        self.helper.form_tag = False
        # --- NUEVA MODIFICACIÓN: Añadir help_text para verificación ---
        self.fields['subproceso_padre'].help_text = "Primero debe elegir un Proceso para ver las opciones de subprocesos."
        # --- FIN NUEVA MODIFICACIÓN ---



        # --- MODIFICACIÓN CLAVE: Lógica unificada para proceso_selector y subproceso_padre queryset ---
        proceso_id_for_queryset = None

        # Añadir un print para depuración
        print(f"DEBUG FORMS: FuncionForm __init__ called. self.data: {self.data}")

        # 1. Priorizar el valor de 'proceso_selector' si el formulario fue enviado (self.data)
        if self.data and 'proceso_selector' in self.data and self.data['proceso_selector']:
            try:
                proceso_id_for_queryset = int(self.data['proceso_selector'])
                # Usamos self.fields[...].initial para asegurar que Django lo renderice como 'selected'
                self.fields['proceso_selector'].initial = proceso_id_for_queryset 
                print(f"DEBUG FORMS: Proceso selector from POST: {proceso_id_for_queryset}. Setting initial.")
            except (ValueError, TypeError):
                print("DEBUG FORMS: Invalid proceso_selector ID in POST data.")
                pass # Si el valor no es un ID válido, no lo usamos

        # 2. Si no hay datos de POST para 'proceso_selector', y estamos editando una instancia existente,
        #    usar el proceso padre de la función existente.
        elif self.instance.pk and self.instance.subproceso_padre:
            proceso_id_for_queryset = self.instance.subproceso_padre.proceso_padre.pk
            self.fields['proceso_selector'].initial = proceso_id_for_queryset # Asegura que el valor se mantenga en el HTML
            print(f"DEBUG FORMS: Proceso selector from instance: {proceso_id_for_queryset}. Setting initial.")

        # 3. Filtrar el queryset de 'subproceso_padre' basado en el proceso_id determinado
        if proceso_id_for_queryset:
            self.fields['subproceso_padre'].queryset = SubProceso.objects.filter(proceso_padre_id=proceso_id_for_queryset)
            print(f"DEBUG FORMS: Filtering subproceso_padre queryset by proceso_id: {proceso_id_for_queryset}")
        else:
            self.fields['subproceso_padre'].queryset = SubProceso.objects.none() # Vacío si no hay proceso seleccionado
            print("DEBUG FORMS: Subproceso_padre queryset set to empty.")

        # Si el formulario está ligado a datos y hay un subproceso_padre enviado,
        # y este subproceso no está en el queryset actual, esto puede causar el error "Select a valid choice".
        # Django espera que la opción seleccionada esté en el queryset del campo.
        # Ya la lógica de arriba debería asegurar que el queryset se filtra correctamente.
        # Si el error persiste, significa que el ID enviado no existe en la base de datos
        # o que el proceso_selector no se está enviando correctamente.
        # --- FIN MODIFICACIÓN CLAVE ---


    def clean_proceso_selector(self):
        # Este campo es solo para la UI, no necesitamos guardarlo en el modelo
        return self.cleaned_data['proceso_selector']

    def clean(self):
        cleaned_data = super().clean()
        subproceso_padre = cleaned_data.get('subproceso_padre')

        if not subproceso_padre:
            self.add_error('subproceso_padre', "Una función debe estar asociada a un Subproceso.")
        
        return cleaned_data
