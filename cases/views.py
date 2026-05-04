import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from accounts.auth import require_token

from .models import CaseAlert, CaseNote, PushDevice, SavedCase, SavedOrder


def _body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return {}


def _case_payload(item):
    payload = dict(item.payload)
    payload["synced_at"] = item.updated_at.isoformat()
    return payload


def _order_payload(item):
    payload = dict(item.payload)
    payload["synced_at"] = item.updated_at.isoformat()
    return payload


def _note_payload(item):
    return {
        "advocate_phone": item.advocate.phone,
        "case_id": item.case_id,
        "text": item.text,
        "updated_at": item.updated_at.isoformat(),
    }


def _alert_payload(item):
    return {
        "id": str(item.id),
        "case_id": item.case_id,
        "case_title": item.case_title,
        "message": item.message,
        "due_date": item.due_date,
        "created_at": item.created_at.isoformat(),
        "unread": item.unread,
        "payload": item.payload,
    }


@csrf_exempt
@require_token
def saved_cases(request):
    if request.method == "GET":
        rows = SavedCase.objects.filter(advocate=request.advocate)
        return JsonResponse({"results": [_case_payload(item) for item in rows]})

    if request.method == "POST":
        data = _body(request)
        case_id = data.get("id") or data.get("cnr")
        if not case_id:
            return JsonResponse({"error": "case id or CNR required"}, status=400)

        item, _ = SavedCase.objects.update_or_create(
            advocate=request.advocate,
            case_id=case_id,
            defaults={
                "cnr": data.get("cnr", ""),
                "title": data.get("title", "Untitled case"),
                "payload": data,
            },
        )
        return JsonResponse({"ok": True, "case": _case_payload(item)})

    return JsonResponse({"error": "Unsupported method"}, status=405)


@csrf_exempt
@require_token
def saved_case_detail(request, case_id):
    if request.method != "DELETE":
        return JsonResponse({"error": "DELETE required"}, status=405)

    SavedCase.objects.filter(advocate=request.advocate, case_id=case_id).delete()
    return JsonResponse({"ok": True})


@csrf_exempt
@require_token
def case_notes(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    data = _body(request)
    case_id = str(data.get("case_id", "")).strip()
    text = str(data.get("text", "")).strip()
    if not case_id:
        return JsonResponse({"error": "case id required"}, status=400)
    if len(text) > 10000:
        return JsonResponse({"error": "note is too long"}, status=400)

    item, _ = CaseNote.objects.update_or_create(
        advocate=request.advocate,
        case_id=case_id,
        defaults={"text": text},
    )
    return JsonResponse({"ok": True, "note": _note_payload(item)})


@require_token
def case_note_detail(request, case_id):
    if request.method != "GET":
        return JsonResponse({"error": "GET required"}, status=405)

    item = CaseNote.objects.filter(
        advocate=request.advocate,
        case_id=case_id,
    ).first()
    if item is None:
        return JsonResponse({"note": None})
    return JsonResponse({"note": _note_payload(item)})


@csrf_exempt
@require_token
def saved_orders(request):
    if request.method == "GET":
        rows = SavedOrder.objects.filter(advocate=request.advocate)
        return JsonResponse({"results": [_order_payload(item) for item in rows]})

    if request.method == "POST":
        data = _body(request)
        order_id = data.get("id")
        if not order_id:
            return JsonResponse({"error": "order id required"}, status=400)

        item, _ = SavedOrder.objects.update_or_create(
            advocate=request.advocate,
            order_id=order_id,
            defaults={
                "case_id": data.get("case_id", ""),
                "title": data.get("title", "Order"),
                "payload": data,
            },
        )
        return JsonResponse({"ok": True, "order": _order_payload(item)})

    return JsonResponse({"error": "Unsupported method"}, status=405)


@csrf_exempt
@require_token
def alerts(request):
    if request.method == "GET":
        rows = CaseAlert.objects.filter(advocate=request.advocate)
        return JsonResponse({"results": [_alert_payload(item) for item in rows]})

    if request.method == "POST":
        data = _body(request)
        case_id = str(data.get("case_id", "")).strip()
        if not case_id:
            return JsonResponse({"error": "case id required"}, status=400)

        item, _ = CaseAlert.objects.update_or_create(
            advocate=request.advocate,
            case_id=case_id,
            defaults={
                "case_title": str(data.get("case_title", ""))[:240],
                "message": str(data.get("message", ""))[:255],
                "due_date": str(data.get("due_date", ""))[:80],
                "payload": data.get("payload", {}),
                "unread": True,
            },
        )
        return JsonResponse({"ok": True, "alert": _alert_payload(item)})

    return JsonResponse({"error": "Unsupported method"}, status=405)


@csrf_exempt
@require_token
def alert_detail(request, alert_id):
    if request.method != "DELETE":
        return JsonResponse({"error": "DELETE required"}, status=405)

    CaseAlert.objects.filter(advocate=request.advocate, id=alert_id).delete()
    return JsonResponse({"ok": True})


@csrf_exempt
@require_token
def push_devices(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    data = _body(request)
    token = str(data.get("token", "")).strip()
    if not token:
        return JsonResponse({"error": "device token required"}, status=400)

    item, _ = PushDevice.objects.update_or_create(
        token=token,
        defaults={
            "advocate": request.advocate,
            "platform": str(data.get("platform", ""))[:40],
            "device_id": str(data.get("device_id", ""))[:180],
            "enabled": bool(data.get("enabled", True)),
        },
    )
    return JsonResponse(
        {
            "ok": True,
            "device": {
                "id": item.id,
                "platform": item.platform,
                "enabled": item.enabled,
                "last_seen_at": item.last_seen_at.isoformat(),
            },
        }
    )
