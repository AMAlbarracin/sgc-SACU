# kpi_dashboard/views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required
def admin_dashboard(request):
    """Dashboard administrativo principal"""
    return render(request, 'dashboards/admin_dashboard.html')

