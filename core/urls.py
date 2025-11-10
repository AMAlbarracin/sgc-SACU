# core/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('usuarios/crear/', views.crear_usuario_rol, name='crear_usuario'),
    path('usuarios/listar/', views.ListarUsuariosView.as_view(), name='listar_usuarios'),
    path('usuarios/<int:pk>/editar/', views.EditarUsuarioCompletoView.as_view(), name='editar_usuario'),
]

