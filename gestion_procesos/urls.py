# gestion_procesos/urls.py
from django.urls import path
from . import views

app_name = 'procesos' # Define el namespace de la app

urlpatterns = [
    # Vista principal de la lista de procesos
    path('', views.lista_procesos, name='lista_procesos'),

    # URLs AJAX para cargar formularios en modales
    path('crear_proceso_modal_ajax/', views.crear_proceso_modal_ajax, name='crear_proceso_modal_ajax'),
    path('crear_subproceso_modal_ajax/', views.crear_subproceso_modal_ajax, name='crear_subproceso_modal_ajax'),
    path('crear_funcion_modal_ajax/', views.crear_funcion_modal_ajax, name='crear_funcion_modal_ajax'),

    # URLs AJAX para guardar datos desde modales
    path('guardar_proceso_ajax/', views.guardar_proceso_ajax, name='guardar_proceso_ajax'),
    path('guardar_subproceso_ajax/', views.guardar_subproceso_ajax, name='guardar_subproceso_ajax'),
    path('guardar_funcion_ajax/', views.guardar_funcion_ajax, name='guardar_funcion_ajax'),

    # URLs AJAX para Select2 encadenados
    path('get_subprocesos_ajax/', views.get_subprocesos_ajax, name='get_subprocesos_ajax'),
    path('get_funciones_ajax/', views.get_funciones_ajax, name='get_funciones_ajax'),
    
    # URLs para edición y eliminación (pueden ser modales o páginas completas)
    path('editar_proceso_ajax/<int:pk>/', views.editar_proceso_ajax, name='editar_proceso_ajax'),
    path('editar_subproceso_ajax/<int:pk>/', views.editar_subproceso_ajax, name='editar_subproceso_ajax'),
    path('editar_funcion_ajax/<int:pk>/', views.editar_funcion_ajax, name='editar_funcion_ajax'),
    
    path('eliminar_proceso_ajax/<int:pk>/', views.eliminar_proceso_ajax, name='eliminar_proceso_ajax'),
    path('eliminar_subproceso_ajax/<int:pk>/', views.eliminar_subproceso_ajax, name='eliminar_subproceso_ajax'),
    path('eliminar_funcion_ajax/<int:pk>/', views.eliminar_funcion_ajax, name='eliminar_funcion_ajax'),
]

