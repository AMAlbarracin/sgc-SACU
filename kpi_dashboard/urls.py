# kpi_dashboard/urls.py
from django.urls import path
from .api.views import kpi_documentos, kpi_personal, kpi_no_conformidades
from . import views

urlpatterns = [
    # APIs JSON
    path('api/documentos/', kpi_documentos, name='kpi_documentos'),
    path('api/personal/', kpi_personal, name='kpi_personal'),
    path('api/noconformidades/', kpi_no_conformidades, name='kpi_nc'),
    
    # Dashboard HTML
    path('', views.admin_dashboard, name='admin_dashboard'),
]