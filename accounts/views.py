import json
import random

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Advocate, AuthToken, OtpCode


def _body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return {}


def _normalize_phone(phone):
    return "".join(ch for ch in str(phone) if ch.isdigit())


def _valid_indian_mobile(phone):
    return len(phone) == 10 and phone[0] in "6789" and phone.isdigit()


@csrf_exempt
def request_otp(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    data = _body(request)
    phone = _normalize_phone(data.get("phone", ""))
    if not _valid_indian_mobile(phone):
        return JsonResponse(
            {"error": "Enter a valid 10 digit Indian mobile number"},
            status=400,
        )

    code = f"{random.randint(100000, 999999)}"
    OtpCode.objects.create(phone=phone, code=code)

    return JsonResponse(
        {
            "ok": True,
            "phone": phone,
            "message": "OTP generated",
            "dev_otp": code,
        }
    )


@csrf_exempt
def verify_otp(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    data = _body(request)
    phone = _normalize_phone(data.get("phone", ""))
    code = str(data.get("otp", "")).strip()
    name = str(data.get("name", "")).strip()
    if not _valid_indian_mobile(phone):
        return JsonResponse(
            {"error": "Enter a valid 10 digit Indian mobile number"},
            status=400,
        )
    if not code.isdigit() or len(code) != 6:
        return JsonResponse({"error": "OTP must be 6 digits"}, status=400)

    otp = (
        OtpCode.objects.filter(phone=phone, code=code)
        .order_by("-created_at")
        .first()
    )
    if otp is None or not otp.is_valid():
        return JsonResponse({"error": "Invalid or expired OTP"}, status=400)

    otp.used = True
    otp.save(update_fields=["used"])

    advocate, _ = Advocate.objects.get_or_create(phone=phone)
    if name and advocate.name != name:
        advocate.name = name
        advocate.save(update_fields=["name"])

    token = AuthToken.objects.create(advocate=advocate)
    return JsonResponse(
        {
            "ok": True,
            "token": str(token.key),
            "advocate": {
                "id": advocate.id,
                "phone": advocate.phone,
                "name": advocate.name,
            },
        }
    )
