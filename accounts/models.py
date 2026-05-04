import uuid

from django.db import models
from django.utils import timezone


class Advocate(models.Model):
    phone = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.phone


class OtpCode(models.Model):
    phone = models.CharField(max_length=20)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    used = models.BooleanField(default=False)

    def is_valid(self):
        age = timezone.now() - self.created_at
        return not self.used and age.total_seconds() <= 300


class AuthToken(models.Model):
    advocate = models.ForeignKey(
        Advocate,
        on_delete=models.CASCADE,
        related_name="tokens",
    )
    key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.advocate.phone}:{self.key}"
