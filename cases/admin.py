from django.contrib import admin

from .models import CaseAlert, SavedCase, SavedOrder

admin.site.register(SavedCase)
admin.site.register(SavedOrder)
admin.site.register(CaseAlert)
