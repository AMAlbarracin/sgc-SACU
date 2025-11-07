from django.contrib import admin
from .models import TipoDocumento, Documento, HistorialDocumento

# Register your models here.
admin.site.register(TipoDocumento)
admin.site.register(Documento)
admin.site.register(HistorialDocumento)
