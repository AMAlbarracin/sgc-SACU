# autoevaluacion/forms.py
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Fieldset, Submit, Row, Column
from .models import RegistroAutoevaluacion, Componente
from gestion_personal.models import Personal
from gestion_calidad_core.models import NoConformidad

class RegistroAutoevaluacionForm(forms.ModelForm):
    class Meta:
        model = RegistroAutoevaluacion
        fields = [
            'componente', 
            'tipo_arcusur',  # ← CORREGIDO: era 'tipo_nc'
            'descripcion',
            'acciones_mejora', 
            'estrategia_institucional'
        ]
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 4}),
            'acciones_mejora': forms.Textarea(attrs={'rows': 3}),
            'estrategia_institucional': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['componente'].queryset = Componente.objects.select_related('dimension').order_by('codigo')
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Fieldset(
                'Registro ARCU-SUR',
                Row(
                    Column('componente', css_class='form-group col-md-6 mb-0'),
                    Column('tipo_arcusur', css_class='form-group col-md-6 mb-0'),
                    css_class='form-row'
                ),
                'descripcion',
                'acciones_mejora',
                'estrategia_institucional',
            ),
            Submit('submit', '💾 Guardar Registro', css_class='btn btn-primary btn-lg mt-3')
        )
        
class VincularNoConformidadForm(forms.ModelForm):
    """Formulario para vincular un registro ARCU-SUR con una NoConformidad."""
    responsable_cierre = forms.ModelChoiceField(
        queryset=Personal.objects.filter(situacion_activa='ACTIVO'),
        label="Responsable de la acción",
        required=True
    )
    fecha_planificada_fin = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="Fecha límite",
        required=True
    )
    tipo_nc = forms.ChoiceField(
        choices=NoConformidad.TIPO_NC_CHOICES,
        label="Tipo de No Conformidad",
        initial='MENOR'
    )

    class Meta:
        model = RegistroAutoevaluacion
        fields = []  # No necesitamos campos del modelo aquí

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Fieldset(
                'Crear No Conformidad para este aspecto desfavorable',
                'tipo_nc',
                'responsable_cierre',
                'fecha_planificada_fin',
            ),
            Submit('submit', '🔗 Vincular con Gestión de Calidad', css_class='btn btn-warning')
        )