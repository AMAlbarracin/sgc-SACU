# gestion_documental/forms.py
from django import forms
from django.forms.widgets import DateInput, Select, FileInput # Añadir FileInput
from .models import Documento, TipoDocumento, ArchivoAdjunto # Asegúrate de importar TipoDocumento también
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Submit, Row, Column, HTML # Añadir HTML para mensajes


class TipoDocumentoForm(forms.ModelForm):
    class Meta:
        model = TipoDocumento
        fields = '__all__'
        labels = {
            'nombre': 'Nombre del Tipo de Documento',
            'descripcion': 'Descripción',
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Field('nombre'),
            Field('descripcion'),
        )
        self.helper.form_tag = False # Para usar en modales o como parte de otros formularios

class DocumentoForm(forms.ModelForm):
    class Meta:
        model = Documento
        # Especificar los campos que realmente quieres en el formulario.
        # Excluimos 'codigo', 'version', 'fecha_creacion', 'estado' si se manejan automáticamente o en otra UI.
        # Incluimos los responsables y asociados si se van a gestionar desde este formulario.
        fields = [
            'titulo', 'tipo_documento', 'contenido', 
            'fecha_ultima_revision', 'fecha_aprobacion', 
            'creado_por', 'aprobado_por',
            'proceso_asociado', 'subproceso_asociado', 'funcion_asociada',
            'secretaria_responsable', 'instituto_responsable', 'direccion_responsable', 'departamento_responsable',
        ]
        widgets = {
            'fecha_ultima_revision': DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'fecha_aprobacion': DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'tipo_documento': Select(attrs={'class': 'form-control select2'}),
            'contenido': FileInput(attrs={'class': 'form-control-file'}), # Use FileInput for FileField
            'creado_por': Select(attrs={'class': 'form-control select2'}),
            'aprobado_por': Select(attrs={'class': 'form-control select2'}),
            'proceso_asociado': Select(attrs={'class': 'form-control select2'}),
            'subproceso_asociado': Select(attrs={'class': 'form-control select2'}),
            'funcion_asociada': Select(attrs={'class': 'form-control select2'}),
            'secretaria_responsable': Select(attrs={'class': 'form-control select2'}),
            'instituto_responsable': Select(attrs={'class': 'form-control select2'}),
            'direccion_responsable': Select(attrs={'class': 'form-control select2'}),
            'departamento_responsable': Select(attrs={'class': 'form-control select2'}),
        }
        labels = {
            'titulo': 'Título del Documento',
            'tipo_documento': 'Tipo de Documento',
            'contenido': 'Archivo del Documento',
            'fecha_ultima_revision': 'Fecha Última Revisión',
            'fecha_aprobacion': 'Fecha de Aprobación',
            'creado_por': 'Creado por',
            'aprobado_por': 'Aprobado por',
            'proceso_asociado': 'Proceso Asociado',
            'subproceso_asociado': 'Subproceso Asociado',
            'funcion_asociada': 'Función Asociada',
            'secretaria_responsable': 'Secretaría Responsable',
            'instituto_responsable': 'Instituto Responsable',
            'direccion_responsable': 'Dirección Responsable',
            'departamento_responsable': 'Departamento Responsable',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('titulo', css_class='form-group col-md-6 mb-0'),
                Column('tipo_documento', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            Field('contenido'),
            Row(
                Column('fecha_ultima_revision', css_class='form-group col-md-6 mb-0'),
                Column('fecha_aprobacion', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('creado_por', css_class='form-group col-md-6 mb-0'),
                Column('aprobado_por', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            HTML('<h6 class="mt-3 mb-2">Asociaciones (Opcional)</h6>'),
            Row(
                Column('proceso_asociado', css_class='form-group col-md-4 mb-0'),
                Column('subproceso_asociado', css_class='form-group col-md-4 mb-0'),
                Column('funcion_asociada', css_class='form-group col-md-4 mb-0'),
                css_class='form-row'
            ),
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
            # Submit('submit', 'Guardar Documento', css_class='btn btn-primary mt-3') # Este botón será manejado por el JS del modal
        )
        self.helper.form_tag = False # Muy importante si lo vas a incrustar en un modal AJAX
        
class ArchivoAdjuntoForm(forms.ModelForm):
    """
    Formulario simple para el modelo ArchivoAdjunto.
    """
    class Meta:
        model = ArchivoAdjunto
        fields = ['titulo', 'archivo']
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Título de Bachiller'}),
            'archivo': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.doc,.docx,.jpg,.png'}),
        }

