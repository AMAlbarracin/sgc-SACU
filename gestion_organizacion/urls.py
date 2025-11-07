# gestion_organizacion/urls.py
from django.urls import path
from . import views

app_name = 'organizacion' # Usando el app_name correcto 'organizacion'

urlpatterns = [
    # URLs para operaciones AJAX de creación de unidades
    path('crear/<str:unit_type>/', views.create_unidad_ajax, name='create_unidad_ajax'),
    
    # URL para la búsqueda AJAX de unidades en el modal
    path('buscar_unidad_modal_ajax/', views.buscar_unidad_modal_ajax, name='buscar_unidad_modal_ajax'),

    # URLs para edición de unidades vía AJAX (NUEVAS)
    path('editar/<str:unit_type>/<int:pk>/', views.update_unidad_ajax, name='update_unidad_ajax'),

    # URLs para eliminación de unidades vía AJAX (NUEVAS)
    path('eliminar/<str:unit_type>/<int:pk>/', views.delete_unidad_ajax, name='delete_unidad_ajax'),

    # URL para la vista principal del Organigrama (listado y visualización)
    path('organigrama/', views.organigrama_view, name='organigrama_view'),
    
    # Si tienes una vista que devuelve opciones para Select2 o similar.
    path('get-unidad-choices/', views.get_unidad_choices, name='get_unidad_choices'), 
    
    # Necesitas crear la función `unidad_detail_ajax` o la que sea en `views.py` si no existe.
    path('get-unidad-detail/', views.get_unidad_detail, name='get_unidad_detail'), 

    # ... (Mantén las URLs de Responsables comentadas por ahora) ...
    
    
]