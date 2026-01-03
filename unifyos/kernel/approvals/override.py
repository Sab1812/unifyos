from django.utils.timezone import now
from datetime import timedelta
from django.db import transaction

from .models import ApprovalInstance, BreakGlassOverride


class BreakGlassEngine:
    """
    Emergency override execution.
    """

    @staticmethod
    def invoke_override(
        *,
        instance: ApprovalInstance,
        user,
        action,
        justification,
        duration_minutes=60
    ):
        if instance.status != "PENDING":
            raise ValueError("Cannot override a completed approval")

        expires_at = now() + timedelta(minutes=duration_minutes)

        with transaction.atomic():
            BreakGlassOverride.objects.create(
                approval_instance=instance,
                invoked_by=user,
                justification=justification,
                action=action,
                expires_at=expires_at
            )

            if action == "FORCE_APPROVE":
                instance.status = "APPROVED"
                instance.save()

            elif action == "FORCE_REJECT":
                instance.status = "REJECTED"
                instance.save()

            elif action == "SKIP_STEP":
                instance.current_step += 1
                instance.save()

        return instance
