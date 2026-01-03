import uuid
from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User


class Role(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE
    )

    name = models.CharField(max_length=100)

    description = models.TextField(blank=True)

    department = models.ForeignKey(
        "departments.Department",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="roles"
    )

    def __str__(self):
        return self.name


class RoleAssignment(models.Model):
    """
    Assigns a role to a user inside an organization.
    THIS is the authority primitive.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="role_assignments"
    )

    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="assignments"
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("organization", "user", "role")

    def __str__(self):
        return f"{self.user} → {self.role}"


class Delegation(models.Model):
    """
    Temporary delegation of authority (OOO / continuity).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE
    )

    from_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="delegations_given"
    )

    to_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="delegations_received"
    )

    start_at = models.DateTimeField()
    end_at = models.DateTimeField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def is_current(self):
        now = timezone.now()
        return self.is_active and self.start_at <= now <= self.end_at

    def __str__(self):
        return f"{self.from_user} → {self.to_user}"
