"""
URL configuration for SACU project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from . import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views


urlpatterns = [
    # Autenticación - Poner PRIMERO para que sean las URLs base
    path('accounts/login/', auth_views.LoginView.as_view(), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
        
    
    path('admin/', admin.site.urls),
    
    path ('', views.home, name='home'), #Vista principal que carga base.html
    path ('home_ajax/', views.home_ajax, name='home_ajax'), # Vista que devuelve solo el fragmento AJAX
    path('core/', include('core.urls')),
    path ('personal/', include('gestion_personal.urls')),
    path ('organizacion/', include('gestion_organizacion.urls')),
    path ('documental/', include('gestion_documental.urls')),
    #path ('procesos/', include('gestion_procesos.urls')),
    path('procesos/', include('gestion_procesos.urls', namespace='procesos')),
    # ... otras includes de apps si las tienes ya (ej. path('procesos/', include('gestion_procesos.urls')))   
    #path('proyectos/', include('openproj_app.urls', namespace='proyectos')),
    path('redmine_integration/', include('redmine_integration.urls', namespace='redmine_integration')),
    path('autoevaluacion/', include('autoevaluacion.urls', namespace='autoevaluacion')),
    path('dashboard/', include('kpi_dashboard.urls')),
    
] 
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
