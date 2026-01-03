from .models import ExecutiveBriefingSnapshot
from .analytics import ApprovalAnalyticsService


class ExecutiveBriefingService:
    """
    Handles snapshot capture and briefing generation.
    """

    @staticmethod
    def capture_snapshot(org):
        snapshot = ExecutiveBriefingSnapshot.objects.create(
            organization=org,
            overview=ApprovalAnalyticsService.approval_overview(org),
            aging=ApprovalAnalyticsService.approval_aging_buckets(org),
            aging_by_step=list(
                ApprovalAnalyticsService.aging_by_step(org)
            ),
        )
        return snapshot

    @staticmethod
    def get_previous_snapshot(org):
        return (
            ExecutiveBriefingSnapshot.objects.filter(
                organization=org
            )
            .order_by("-captured_at")[1:2]
            .first()
        )
    @staticmethod
    def compute_delta(current, previous):
        if not previous:
            return {"note": "First snapshot — no historical comparison available."}

        return {
            "pending_delta": (
                current.overview["pending"]
                - previous.overview["pending"]
            ),
            "critical_aging_delta": (
                current.aging["7_plus_days"]
                - previous.aging["7_plus_days"]
            ),
        }
