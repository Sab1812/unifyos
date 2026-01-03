from django.db.models import Count
from django.utils import timezone
from datetime import timedelta

from .models import ApprovalInstance, ApprovalStep
from kernel.rbac.models import RoleAssignment, Delegation


class OrgContinuityService:
    """
    Detects authority risk, bottlenecks, and continuity gaps.
    """

    @staticmethod
    def approval_bottlenecks(organization, days=3):
        """
        Approvals pending longer than N days.
        """
        cutoff = timezone.now() - timedelta(days=days)

        return ApprovalInstance.objects.filter(
            policy__organization=organization,
            status="PENDING",
            created_at__lte=cutoff,
        )

    @staticmethod
    def authority_concentration(organization):
        """
        Detects roles carrying excessive approval load.
        """
        return (
            ApprovalStep.objects
            .filter(policy__organization=organization)
            .values("approver_type", "approver_id")
            .annotate(load=Count("id"))
            .order_by("-load")
        )

    @staticmethod
    def missing_delegations(organization):
        """
        Roles with authority but no active delegation.
        """
        now = timezone.now()

        active_delegations = Delegation.objects.filter(
            organization=organization,
            is_active=True,
            start_at__lte=now,
            end_at__gte=now,
        ).values_list("from_user_id", flat=True)

        return RoleAssignment.objects.filter(
            organization=organization
        ).exclude(user_id__in=active_delegations)
