from django.contrib.auth.models import User
from kernel.identity.models import OrganizationMember
from kernel.rbac.models import RoleAssignment
from .engine import ApprovalEngine


class ApprovalEligibilityResolver:
    """
    Resolves who is legally allowed to act on an approval step.
    """

    @staticmethod
    def get_eligible_approvers(instance):
        """
        Returns a queryset of Users eligible to approve
        the current step of the approval instance.
        """

        step = ApprovalEngine.get_current_step(instance)
        if not step:
            return User.objects.none()

        organization = instance.policy.organization

        # Active members only
        active_members = OrganizationMember.objects.filter(
            organization=organization,
            status="ACTIVE"
        )

        # USER-based approval
        if step.approver_type == "USER":
            return User.objects.filter(
                id=step.approver_id,
                org_memberships__in=active_members
            )

        # ROLE-based approval
        if step.approver_type == "ROLE":
            role_assignments = RoleAssignment.objects.filter(
                role_id=step.approver_id,
                scope_type=instance.policy.scope_type,
                scope_id=organization.id  # department scope later
            )

            return User.objects.filter(
                id__in=role_assignments.values_list("user_id", flat=True),
                org_memberships__in=active_members
            )

        # AI-based approval
        if step.approver_type == "AI":
            return User.objects.filter(
                id__in=active_members.filter(
                    member_type="AI"
                ).values_list("user_id", flat=True)
            )

        return User.objects.none()
