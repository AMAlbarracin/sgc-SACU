from django.contrib import admin
from .models import ParteInteresada, MecanismoFeedback, RegistroFeedback

# Register your models here.
admin.site.register(ParteInteresada)
admin.site.register(MecanismoFeedback)
admin.site.register(RegistroFeedback)
