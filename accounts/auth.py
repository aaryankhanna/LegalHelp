from functools import wraps

from django.http import JsonResponse

from .models import AuthToken


def current_advocate(request):
    header = request.headers.get("Authorization", "")
    if not header.startswith("Token "):
        return None

    key = header.replace("Token ", "", 1).strip()
    token = AuthToken.objects.select_related("advocate").filter(key=key).first()
    if token is None:
        return None
    return token.advocate


def require_token(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        advocate = current_advocate(request)
        if advocate is None:
            return JsonResponse({"error": "Authentication required"}, status=401)
        request.advocate = advocate
        return view(request, *args, **kwargs)

    return wrapper
