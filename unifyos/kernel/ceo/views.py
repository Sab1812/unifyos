from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .analytics import ApprovalHealthService, CEOAnalyticsService

from .predictors import AuthorityDriftService
from kernel.approvals.analytics import ApprovalAnalyticsService
from .analytics import CEOAnalyticsService
from .analytics import ApprovalHealthService


def resolve_ceo_org(user):
    """
    Resolve organization for CEO-level views.
    Priority:
    1. Organization created by user
    2. Any organization user belongs to
    """
    org = user.created_organizations.first()
    if org:
        return org

    return user.organizations.first()


class CEOPredictiveDashboard(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = resolve_ceo_org(request.user)

        if not org:
            return Response(
                {"error": "User not linked to any organization"},
                status=403
            )

        return Response({
            "health": ApprovalHealthService.overview(org),
            "signals": ApprovalHealthService.risk_signals(org),
            "severity": ApprovalHealthService.severity_score(org),
            "bottlenecks": ApprovalHealthService.bottlenecks(org),
            "authority_drift": AuthorityDriftService.detect(org),
            "decision_latency": ApprovalAnalyticsService.approval_aging_buckets(org),
        })


# class CEOCommandCenterView(APIView):
#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         org = resolve_ceo_org(request.user)

#         if not org:
#             return Response(
#                 {"error": "User not linked to any organization"},
#                 status=403
#             )

#         data = {
#             "overview": CEOAnalyticsService.overview(org),
#             "risk_forecast": CEOAnalyticsService.risk_forecast(org),
#             "approval_pressure": CEOAnalyticsService.approval_pressure(org),
#         }

#         return Response(data)
class CEOCommandCenterView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        print("USER:", request.user)
        print("AUTH:", request.auth)

        org = request.user.created_organizations.first()

        if not org:
            return Response(
                {"error": "User is not a CEO of any organization"},
                status=403
            )

        return Response({"ok": True})
