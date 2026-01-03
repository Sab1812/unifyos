from django.db.models import Count
from .models import ApprovalInstance, ApprovalStep
from kernel.rbac.models import Role


class DepartmentAnalyticsService:
    """
    Computes department-level approval intelligence.
    """

    @staticmethod
    def aging_by_department(org):
        """
        Pending approvals grouped by department.
        """

        data = {}

        pending = ApprovalInstance.objects.filter(
            policy__organization=org,
            status="PENDING"
        )

        for inst in pending:
            step = ApprovalStep.objects.filter(
                policy=inst.policy,
                sequence=inst.current_step
            ).first()

            if not step or step.approver_type != "ROLE":
                continue

            role = Role.objects.filter(id=step.approver_id).first()
            if not role or not role.department:
                continue

            dept = role.department.name
            data.setdefault(dept, 0)
            data[dept] += 1

        return data

    @staticmethod
    def authority_load_by_department(org):
        """
        Total approvals waiting per department.
        """

        return DepartmentAnalyticsService.aging_by_department(org)
