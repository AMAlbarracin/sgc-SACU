# gestion_documental/urls.py
from django.urls import path
from . import views

app_name = 'documental' # Define el namespace para poder usar {% url 'documental:...' %}

urlpatterns = [
    # URLs para el modal de creación de documento
    path('crear_documento_modal_ajax/', views.crear_documento_modal_ajax, name='crear_documento_modal_ajax'),
    path('guardar_documento_ajax/', views.guardar_documento_ajax, name='guardar_documento_ajax'),
        
    # URL para el Centro de Documentos (listado principal)
    path('documentos/', views.lista_documentos, name='lista_documentos'),     
    # URL para ver los detalles de un documento (por ID)
    path('documentos/<int:pk>/', views.detalle_documento, name='detalle_documento'),
    # URL para editar un documento (por ID)
    path('documentos/<int:pk>/editar/', views.editar_documento, name='editar_documento'),
    # URL para descargar un documento (por ID)
    path('documentos/<int:pk>/descargar/', views.descargar_documento, name='descargar_documento'),
    
    path('crear_adjunto_modal_ajax/', views.crear_adjunto_modal_ajax, name='crear_adjunto_modal_ajax'),
    path('subir_adjunto_api/', views.subir_adjunto_api, name='subir_adjunto_api'),
    path('subir_adjunto_temp_api/', views.subir_adjunto_temp_api, name='subir_adjunto_temp_api'),
    path('eliminar_adjunto_api/', views.eliminar_adjunto_api, name='eliminar_adjunto_api'),
    
    # Puedes añadir más URLs para acciones como aprobar, obsoletar, etc.
    # path('documentos/<int:pk>/aprobar/', views.aprobar_documento, name='aprobar_documento'),
    
    
]