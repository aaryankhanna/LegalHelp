from django.urls import path

from . import views

urlpatterns = [
    path("saved/", views.saved_cases),
    path("saved/<str:case_id>/", views.saved_case_detail),
    path("notes/", views.case_notes),
    path("notes/<str:case_id>/", views.case_note_detail),
    path("orders/", views.saved_orders),
    path("alerts/", views.alerts),
    path("alerts/<int:alert_id>/", views.alert_detail),
    path("push/devices/", views.push_devices),
]
