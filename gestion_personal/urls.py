# gestion_personal/urls.py
from django.urls import path
from . import views

app_name = 'personal' # Define el namespace para poder usar {% url 'personal:...' %}

urlpatterns = [
    
    path('', views.lista_personal, name='lista_personal'),  # Vista dinámica inicial
    path('nuevo/', views.crear_personal_completo, name='crear_personal'),
    path('<int:pk>/editar/', views.editar_personal_completo, name='editar_personal'),

    # 🔽 AGREGAR ESTAS RUTAS
    path('<int:pk>/detalle/', views.detalle_personal, name='detalle_personal'),
    path('<int:pk>/eliminar/', views.eliminar_personal, name='eliminar_personal'),
    path('ajax/', views.lista_personal, name='lista_personal_ajax'),  # Usado en redirect-url post-delete
    
    path('crear_titulo_modal_ajax/', views.crear_titulo_modal_ajax, name= 'crear_titulo_modal_ajax'),
    path('guardar_titulo_ajax/', views.guardar_titulo_ajax, name='guardar_titulo_ajax'),
    path('get_units_by_type_ajax/', views.get_units_by_type_ajax, name='get_units_by_type_ajax'),
    
    path('<int:pk>/download/pdf/', views.download_personal_pdf, name='download_personal_pdf'),
    path('list/download/pdf/', views.download_personal_list_pdf, name='download_personal_list_pdf'),
    
    
    
]