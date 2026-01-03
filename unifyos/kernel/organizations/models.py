import uuid
from django.db import models
from django.conf import settings


class Organization(models.Model):
    """
    A sovereign digital organization.
    Every entity in UnifyOS must belong to exactly one organization.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    name = models.CharField(
        max_length=255,
        help_text="Public organization name"
    )

    legal_name = models.CharField(
        max_length=255,
        blank=True,
        help_text="Registered legal entity name"
    )

    industry = models.CharField(
        max_length=100,
        blank=True
    )

    timezone = models.CharField(
        max_length=50,
        default="UTC"
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        on_delete=models.SET_NULL,
        related_name="created_organizations"
    )

    status = models.CharField(
        max_length=20,
        choices=[
            ("ACTIVE", "ACTIVE"),
            ("SUSPENDED", "SUSPENDED"),
            ("ARCHIVED", "ARCHIVED"),
        ],
        default="ACTIVE"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "organizations"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.id})"
