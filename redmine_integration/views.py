from django.shortcuts import render
from .utils.redmine_client import get_redmine_client

def dashboard(request):
    try:
        redmine = get_redmine_client()
        issues = redmine.issue.all()
        issues_list = [{
            'id': i.id,
            'subject': i.subject,
            'status': i.status.name,
            'author': i.author.name,
            'created_on': i.created_on
        } for i in issues]
    except Exception as e:
        print("Error:", e)
        issues_list = []
    return render(request, 'redmine_integration/redmine_dashboard.html', {'issues': issues_list})