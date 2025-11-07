# autoevaluacion/urls.py
from django.urls import path
from . import views

app_name = 'autoevaluacion' # Define el namespace para poder usar {% url 'personal:...' %}

urlpatterns = [ 
    path('registrar/', views.registrar_registro, name='registrar_registro'),
    path('listar/', views.listar_registros, name='listar_registros'),
    path('dashboard/', views.dashboard_autoevaluacion, name='dashboard_autoevaluacion'),
    path('informe/', views.generar_informe_autoevaluacion, name='generar_informe'),
    path('vincular_nc/<int:registro_id>/', views.vincular_no_conformidad, name='vincular_no_conformidad'),
   
]