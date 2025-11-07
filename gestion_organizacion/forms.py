# gestion_organizacion/forms.py
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Submit, Row, Column, HTML # Añadir Row, Column, HTML para layouts más complejos
from django.forms.widgets import DateInput, Select # Para widgets de fecha y select2 si aplican

from .models import Secretaria, Direccion, Departamento, InstitutoInvestigacion
# No se importan modelos de otras apps aquí, solo se referencian por string si es necesario en FormFields


class SecretariaForm(forms.ModelForm):
    class Meta:
        model = Secretaria
        fields = '__all__' # Considera especificar los campos si no quieres usar todos
        widgets = {
            # Los campos auto_now_add y auto_now no deben tener widgets, Django los maneja.
            # Si quieres fecha_creacion, debe ser un campo regular en el modelo.
            # Para `nombre` con choices, `Select` es el widget predeterminado, pero puedes añadir clases.
            'nombre': Select(attrs={'class': 'form-control select2'}), 
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            # Campos que existen en el modelo Secretaria:
            Field('nombre'), 
            Field('descripcion'),
            
        )
        self.helper.form_tag = False


class DireccionForm(forms.ModelForm):
    class Meta:
        model = Direccion
        fields = '__all__'
        widgets = {
            'secretaria_superior': Select(attrs={'class': 'form-control select2'}),
            # Personal integrante es un ManyToMany, usar SelectMultiple y Select2
            'personal_integrante': forms.SelectMultiple(attrs={'class': 'form-control select2', 'multiple': 'multiple'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            # Campos que existen en el modelo Direccion:
            Field('nombre'), 
            Field('descripcion'), 
            Field('secretaria_superior'), # Nombre corregido
            Field('personal_integrante'),
            # Los campos 'autoridades', 'resolucion_creacion', 'fecha_creacion' fueron eliminados.
            
        )
        self.helper.form_tag = False


class DepartamentoForm(forms.ModelForm):
    class Meta:
        model = Departamento
        fields = '__all__'
        widgets = {
            'direccion_superior': Select(attrs={'class': 'form-control select2'}),
            'secretaria_superior': Select(attrs={'class': 'form-control select2'}),
            'personal_integrante': forms.SelectMultiple(attrs={'class': 'form-control select2', 'multiple': 'multiple'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            # Campos que existen en el modelo Departamento:
            Field('nombre'), 
            Field('descripcion'), 
            HTML('<p class="help-block text-muted">Selecciona Dirección o Secretaría, no ambos.</p>'),
            Row(
                Column('direccion_superior', css_class='form-group col-md-6 mb-0'), # Nombre corregido
                Column('secretaria_superior', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            Field('personal_integrante'),
            # Los campos 'autoridades', 'resolucion_creacion', 'fecha_creacion' fueron eliminados.
            
        )
        self.helper.form_tag = False


class InstitutoInvestigacionForm(forms.ModelForm):
    class Meta:
        model = InstitutoInvestigacion
        fields = '__all__'
        widgets = {
            'secretaria_superior': Select(attrs={'class': 'form-control select2'}),
            'ordenanza_creacion_documento': Select(attrs={'class': 'form-control select2'}), # Asume que Documento también usa select2
            'personal_integrante': forms.SelectMultiple(attrs={'class': 'form-control select2', 'multiple': 'multiple'}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            # Campos que existen en el modelo InstitutoInvestigacion:
            Field('nombre'), 
            Field('descripcion'), 
            Field('secretaria_superior'), # Nombre corregido
            Field('anio_creacion'), 
            Field('nro_ordenanza_creacion'), 
            Field('ordenanza_creacion_documento'),
            Field('personal_integrante'),
            # Los campos 'autoridades', 'resolucion_creacion', 'fecha_creacion' fueron eliminados.
        )
        self.helper.form_tag = False