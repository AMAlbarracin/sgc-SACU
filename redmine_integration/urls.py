# redmine_integration/urls.py
from django.urls import path
from . import views

app_name = 'redmine_integration'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    
]
