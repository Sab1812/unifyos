import uuid
from django.db import models
from django.conf import settings


class OrganizationMember(models.Model):
    """
    A user (human or AI) inside an organization.
    This is the atomic unit of authority.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="org_memberships"
    )

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="members"
    )

    member_type = models.CharField(
        max_length=10,
        choices=[
            ("HUMAN", "HUMAN"),
            ("AI", "AI"),
        ],
        default="HUMAN"
    )

    status = models.CharField(
        max_length=20,
        choices=[
            ("ACTIVE", "ACTIVE"),
            ("SUSPENDED", "SUSPENDED"),
            ("REMOVED", "REMOVED"),
        ],
        default="ACTIVE"
    )

    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "organization_members"
        unique_together = ("user", "organization")

    def __str__(self):
        return f"{self.user} @ {self.organization}"
