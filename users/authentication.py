from django.conf import settings
from rest_framework.authentication import SessionAuthentication
class CsrfExemptSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request):
        if settings.DEBUG:
            return
        super().enforce_csrf(request)