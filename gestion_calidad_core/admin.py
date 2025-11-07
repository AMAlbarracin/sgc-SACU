from django.contrib import admin
from .models import NoConformidad, AccionCorrectivaPreventiva, ProgramaAuditoria, Auditoria, HallazgoAuditoria, RiesgoOportunidad

# Register your models here.
admin.site.register(NoConformidad)
admin.site.register(AccionCorrectivaPreventiva)
admin.site.register(ProgramaAuditoria)
admin.site.register(Auditoria)
admin.site.register(HallazgoAuditoria)
admin.site.register(RiesgoOportunidad)
