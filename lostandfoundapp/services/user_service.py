from typing import Tuple
from django.db import transaction
from lostandfoundapp.models import User

@transaction.atomic
def get_or_create_user(*, device_id: str, device_brand: str, full_name: str = "") -> Tuple[User, bool]:
    """
    Idempotent creation: same device_id + brand returns the same user.
    """
    # Build the composite the same way as the model does
    composite = f"{device_brand}:{device_id}".strip()

    try:
        user = User.objects.get(composite_key=composite)
        created = False
    except User.DoesNotExist:
        user = User(device_id=device_id, device_brand=device_brand, full_name=full_name)
        user.save()
        created = True

    # Optionally update full_name if client sends a new one
    if full_name and user.full_name != full_name:
        user.full_name = full_name
        user.save(update_fields=["full_name", "updated_at"])

    return user, created
