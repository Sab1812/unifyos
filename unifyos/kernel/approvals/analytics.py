from django.db.models import Count
from django.utils.timezone import now
from datetime import timedelta

from .models import ApprovalInstance, ApprovalAction


class ApprovalAnalyticsService:
    """
    Read-only analytics for CEO command center.
    """

    @staticmethod
    def approval_overview(organization):
        return {
            "total": ApprovalInstance.objects.filter(
                policy__organization=organization
            ).count(),

            "pending": ApprovalInstance.objects.filter(
                policy__organization=organization,
                status="PENDING"
            ).count(),

            "approved": ApprovalInstance.objects.filter(
                policy__organization=organization,
                status="APPROVED"
            ).count(),

            "rejected": ApprovalInstance.objects.filter(
                policy__organization=organization,
                status="REJECTED"
            ).count(),
        }

    @staticmethod
    def stuck_approvals(organization, days=3):
        threshold = now() - timedelta(days=days)

        return ApprovalInstance.objects.filter(
            policy__organization=organization,
            status="PENDING",
            created_at__lt=threshold
        ).order_by("created_at")

    @staticmethod
    def authority_concentration(organization):
        return (
            ApprovalAction.objects.filter(
                approval_instance__policy__organization=organization
            )
            .values("actor_id")
            .annotate(approvals=Count("id"))
            .order_by("-approvals")[:10]
        )

    # 🔥 NEW — Aging heatmap buckets
    @staticmethod
    def approval_aging_buckets(organization):
        now_ts = now()

        qs = ApprovalInstance.objects.filter(
            policy__organization=organization,
            status="PENDING"
        )

        return {
            "0_1_days": qs.filter(
                created_at__gte=now_ts - timedelta(days=1)
            ).count(),

            "1_3_days": qs.filter(
                created_at__lt=now_ts - timedelta(days=1),
                created_at__gte=now_ts - timedelta(days=3)
            ).count(),

            "3_7_days": qs.filter(
                created_at__lt=now_ts - timedelta(days=3),
                created_at__gte=now_ts - timedelta(days=7)
            ).count(),

            "7_plus_days": qs.filter(
                created_at__lt=now_ts - timedelta(days=7)
            ).count(),
        }

    # 🔥 NEW — Step-level bottlenecks
    @staticmethod
    def aging_by_step(organization):
        return (
            ApprovalInstance.objects.filter(
                policy__organization=organization,
                status="PENDING"
            )
            .values("current_step")
            .annotate(count=Count("id"))
            .order_by("current_step")
        )
