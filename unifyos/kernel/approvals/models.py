import uuid
from django.db import models


class ApprovalPolicy(models.Model):
    """
    Constitutional approval rule.
    Example: Expense Approval Policy
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        related_name="approval_policies"
    )

    name = models.CharField(max_length=255)

    trigger_event = models.CharField(
        max_length=100,
        help_text="Event that triggers approval (e.g. EXPENSE_CREATED)"
    )

    scope_type = models.CharField(
        max_length=20,
        choices=[
            ("ORG", "ORG"),
            ("DEPARTMENT", "DEPARTMENT"),
        ]
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "approval_policies"
        unique_together = ("organization", "trigger_event", "scope_type")

    def __str__(self):
        return f"{self.name} ({self.trigger_event})"
class ApprovalStep(models.Model):
    """
    One ordered step in an approval policy.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    policy = models.ForeignKey(
        ApprovalPolicy,
        on_delete=models.CASCADE,
        related_name="steps"
    )

    sequence = models.PositiveIntegerField()

    approver_type = models.CharField(
        max_length=20,
        choices=[
            ("ROLE", "ROLE"),
            ("USER", "USER"),
            ("AI", "AI"),
        ]
    )

    approver_id = models.UUIDField(
        help_text="Role ID, User ID, or AI User ID"
    )

    conditions = models.JSONField(
        blank=True,
        null=True,
        help_text="Optional conditions (amount > 100000, etc.)"
    )

    class Meta:
        db_table = "approval_steps"
        unique_together = ("policy", "sequence")
        ordering = ["sequence"]

    def __str__(self):
        return f"Step {self.sequence} for {self.policy.name}"
class ApprovalInstance(models.Model):
    """
    A runtime approval execution instance.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    policy = models.ForeignKey(
        ApprovalPolicy,
        on_delete=models.CASCADE
    )

    entity_type = models.CharField(
        max_length=100,
        help_text="What is being approved (EXPENSE, HIRE, etc.)"
    )

    entity_id = models.UUIDField()

    status = models.CharField(
        max_length=20,
        choices=[
            ("PENDING", "PENDING"),
            ("APPROVED", "APPROVED"),
            ("REJECTED", "REJECTED"),
        ],
        default="PENDING"
    )

    current_step = models.PositiveIntegerField(default=1)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "approval_instances"

    def __str__(self):
        return f"{self.entity_type} [{self.status}]"
class ApprovalAction(models.Model):
    """
    Immutable audit record of approval actions.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    approval_instance = models.ForeignKey(
        ApprovalInstance,
        on_delete=models.CASCADE,
        related_name="actions"
    )

    actor_id = models.UUIDField()

    actor_type = models.CharField(
        max_length=10,
        choices=[
            ("HUMAN", "HUMAN"),
            ("AI", "AI"),
        ]
    )

    action = models.CharField(
        max_length=20,
        choices=[
            ("APPROVED", "APPROVED"),
            ("REJECTED", "REJECTED"),
        ]
    )

    remarks = models.TextField(blank=True)

    acted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "approval_actions"
class ApprovalCondition(models.Model):
    """
    Conditional rule that can add approval steps dynamically.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    policy = models.ForeignKey(
        ApprovalPolicy,
        on_delete=models.CASCADE,
        related_name="conditions"
    )

    condition_key = models.CharField(
        max_length=100,
        help_text="e.g. amount, risk_score, vendor_is_new"
    )

    operator = models.CharField(
        max_length=10,
        choices=[
            (">", ">"),
            (">=", ">="),
            ("<", "<"),
            ("<=", "<="),
            ("==", "=="),
            ("!=", "!="),
        ]
    )

    value = models.CharField(
        max_length=100,
        help_text="Threshold value (stored as string, cast at runtime)"
    )

    # Step to inject when condition is met
    inject_approver_type = models.CharField(
        max_length=20,
        choices=[
            ("ROLE", "ROLE"),
            ("USER", "USER"),
            ("AI", "AI"),
        ]
    )

    inject_approver_id = models.UUIDField()

    class Meta:
        db_table = "approval_conditions"

    def __str__(self):
        return f"If {self.condition_key} {self.operator} {self.value}"
class BreakGlassOverride(models.Model):
    """
    Emergency override record.
    Immutable audit of break-glass action.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    approval_instance = models.ForeignKey(
        ApprovalInstance,
        on_delete=models.CASCADE,
        related_name="break_glass_events"
    )

    invoked_by = models.ForeignKey(
        "auth.User",
        on_delete=models.PROTECT
    )

    justification = models.TextField()

    action = models.CharField(
        max_length=20,
        choices=[
            ("FORCE_APPROVE", "FORCE_APPROVE"),
            ("FORCE_REJECT", "FORCE_REJECT"),
            ("SKIP_STEP", "SKIP_STEP"),
        ]
    )

    expires_at = models.DateTimeField(
        help_text="Time when override authority expires"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "break_glass_overrides"
        
class ExecutiveBriefingSnapshot(models.Model):
    """
    Stores point-in-time analytics for executive briefings.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE
    )

    captured_at = models.DateTimeField(auto_now_add=True)

    overview = models.JSONField()
    aging = models.JSONField()
    aging_by_step = models.JSONField()

    class Meta:
        db_table = "executive_briefing_snapshots"
        ordering = ["-captured_at"]


class RiskAssessment(models.Model):
    """
    AI / rules-based risk assessment for an approval-triggering entity.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE
    )

    entity_type = models.CharField(max_length=50)
    entity_id = models.UUIDField()

    risk_score = models.FloatField(
        help_text="0.0 (no risk) → 1.0 (critical risk)"
    )

    risk_factors = models.JSONField(
        help_text="Explainable factors contributing to risk"
    )

    generated_by = models.CharField(
        max_length=20,
        choices=[
            ("AI", "AI"),
            ("RULE", "RULE"),
            ("HYBRID", "HYBRID"),
        ],
        default="RULE"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "risk_assessments"
        indexes = [
            models.Index(fields=["organization", "entity_type", "entity_id"]),
        ]
