from django.db import models
from django.utils import timezone
import hashlib
import uuid

class User(models.Model):
 
    # Safer primary key: 16-byte hex (32 chars) from SHA-256
    id = models.CharField(primary_key=True, max_length=64, editable=False)
    api_key = models.CharField(max_length=36, unique=True, editable=False, default=uuid.uuid4)

    # Raw device identifiers
    device_id = models.CharField(max_length=128)      # e.g., Android ID / IdentifierForVendor
    device_brand = models.CharField(max_length=64)    # “Samsung”, “Xiaomi”, etc.

    # Human-friendly composite (not PK, but unique)
    composite_key = models.CharField(max_length=256, unique=True, editable=False)

    full_name = models.CharField(max_length=128, blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["device_id", "device_brand"]),
        ]
        unique_together = []  # composite_key already unique

    def _build_composite(self) -> str:
        # Your “concatenation of device id and device brand”
        return f"{self.device_brand}:{self.device_id}".strip()

    def _build_pk(self) -> str:
        # Hash the composite so PK stays short and safe.
        comp = self._build_composite()
        return hashlib.sha256(comp.encode("utf-8")).hexdigest()  # 64 chars

    def save(self, *args, **kwargs):
        self.composite_key = self._build_composite()
        if not self.id:
            self.id = self._build_pk()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.full_name or 'User'} ({self.composite_key})"
