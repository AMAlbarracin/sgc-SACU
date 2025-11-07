from django.contrib import admin
from .models import TipoProyectoInvestigacion, ProyectoInvestigacion, CriterioEvaluacion, EvaluacionProyecto, ProyectoIntegrante, DetalleCriterioEvaluacion, IndicadorAvance, TipoProduccionCientifica, ProduccionCientifica, GastoProyecto 

# Register your models here.
admin.site.register(TipoProyectoInvestigacion)
admin.site.register(ProyectoInvestigacion)
admin.site.register(CriterioEvaluacion)
admin.site.register(EvaluacionProyecto)
admin.site.register(ProyectoIntegrante)
admin.site.register(DetalleCriterioEvaluacion)
admin.site.register(IndicadorAvance)
admin.site.register(TipoProduccionCientifica)
admin.site.register(ProduccionCientifica)
admin.site.register(GastoProyecto)



