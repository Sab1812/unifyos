from django.db.models import Count
from django.utils.timezone import now, timedelta

from kernel.approvals.models import ApprovalInstance
from kernel.approvals.analytics import ApprovalAnalyticsService


class ApprovalHealthService:
    """
    Org-wide approval health signals for CEO.
    """

    @staticmethod
    def overview(org):
        total = ApprovalInstance.objects.filter(
            policy__organization=org
        ).count()

        pending = ApprovalInstance.objects.filter(
            policy__organization=org,
            status="PENDING"
        ).count()

        return {
            "total": total,
            "pending": pending,
            "health": "GOOD" if pending < 5 else "WARNING" if pending < 15 else "CRITICAL",
        }

    @staticmethod
    def risk_signals(org):
        return {
            "stale_approvals": ApprovalInstance.objects.filter(
                policy__organization=org,
                status="PENDING",
                created_at__lt=now() - timedelta(days=3),
            ).count(),
        }

    @staticmethod
    def severity_score(org):
        pending = ApprovalInstance.objects.filter(
            policy__organization=org,
            status="PENDING"
        ).count()
        return min(100, pending * 10)

    @staticmethod
    def bottlenecks(org):
        return (
            ApprovalInstance.objects.filter(
                policy__organization=org,
                status="PENDING"
            )
            .values("current_step")
            .annotate(count=Count("id"))
            .order_by("-count")
        )


class CEOAnalyticsService:
    """
    Executive command-center analytics.
    """

    @staticmethod
    def overview(org):
        return {
            "total_approvals": ApprovalInstance.objects.filter(
                policy__organization=org
            ).count(),
            "pending": ApprovalInstance.objects.filter(
                policy__organization=org,
                status="PENDING"
            ).count(),
            "approved": ApprovalInstance.objects.filter(
                policy__organization=org,
                status="APPROVED"
            ).count(),
            "rejected": ApprovalInstance.objects.filter(
                policy__organization=org,
                status="REJECTED"
            ).count(),
        }

    @staticmethod
    def approval_pressure(org):
        pending = ApprovalInstance.objects.filter(
            policy__organization=org,
            status="PENDING"
        ).count()

        return {
            "pending_count": pending,
            "pressure_level": (
                "LOW" if pending < 5 else "MEDIUM" if pending < 15 else "HIGH"
            ),
        }

    @staticmethod
    def risk_forecast(org):
        aging = ApprovalAnalyticsService.approval_aging_buckets(org)

        return {
            "high_risk_next_7_days": aging.get("over_7_days", 0),
            "forecast": "STABLE" if aging.get("over_7_days", 0) < 5 else "ELEVATED",
        }
