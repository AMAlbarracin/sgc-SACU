from django.contrib import admin
from .models import Competencia, PerfilCompetencia, CompetenciaAdquirida, Capacitacion

# Register your models here.
admin.site.register(Competencia)
admin.site.register(PerfilCompetencia)
admin.site.register(CompetenciaAdquirida)
admin.site.register(Capacitacion)
