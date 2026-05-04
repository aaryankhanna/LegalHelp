from django.db import models

from accounts.models import Advocate


class SavedCase(models.Model):
    advocate = models.ForeignKey(
        Advocate,
        on_delete=models.CASCADE,
        related_name="saved_cases",
    )
    case_id = models.CharField(max_length=180)
    cnr = models.CharField(max_length=80, blank=True)
    title = models.CharField(max_length=240)
    payload = models.JSONField()
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("advocate", "case_id")
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.advocate.phone}: {self.title}"


class SavedOrder(models.Model):
    advocate = models.ForeignKey(
        Advocate,
        on_delete=models.CASCADE,
        related_name="saved_orders",
    )
    case_id = models.CharField(max_length=180)
    order_id = models.CharField(max_length=180)
    title = models.CharField(max_length=240)
    payload = models.JSONField()
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("advocate", "order_id")
        ordering = ["-updated_at"]


class CaseNote(models.Model):
    advocate = models.ForeignKey(
        Advocate,
        on_delete=models.CASCADE,
        related_name="case_notes",
    )
    case_id = models.CharField(max_length=180)
    text = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("advocate", "case_id")
        ordering = ["-updated_at"]


class CaseAlert(models.Model):
    advocate = models.ForeignKey(
        Advocate,
        on_delete=models.CASCADE,
        related_name="case_alerts",
    )
    case_id = models.CharField(max_length=180)
    case_title = models.CharField(max_length=240, blank=True)
    message = models.CharField(max_length=255)
    due_date = models.CharField(max_length=80, blank=True)
    payload = models.JSONField(default=dict)
    unread = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class PushDevice(models.Model):
    advocate = models.ForeignKey(
        Advocate,
        on_delete=models.CASCADE,
        related_name="push_devices",
    )
    token = models.CharField(max_length=512, unique=True)
    platform = models.CharField(max_length=40, blank=True)
    device_id = models.CharField(max_length=180, blank=True)
    enabled = models.BooleanField(default=True)
    last_seen_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-last_seen_at"]
