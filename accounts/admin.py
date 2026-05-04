from django.contrib import admin

from .models import Advocate, AuthToken, OtpCode

admin.site.register(Advocate)
admin.site.register(AuthToken)
admin.site.register(OtpCode)
