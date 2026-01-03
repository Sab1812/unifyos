from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .analytics import ApprovalAnalyticsService
from .engine import ApprovalEngine
from .resolvers import ApprovalEligibilityResolver
from .models import ApprovalInstance,ApprovalAction
from .serializers import ApprovalInstanceSerializer,ApprovalActionSerializer
from .override import BreakGlassEngine
from .ai_context import ExecutiveContextBuilder
from .ai_summary import AIExecutiveSummarizer
from .ai_narrative import AIExecutiveNarrativeEngine
from .briefing import ExecutiveBriefingService
from .ai_briefing import AIExecutiveBriefingEngine
from .department_analytics import DepartmentAnalyticsService
from .ai_department_summary import AIDepartmentSummaryEngine
from .ai_advisor import ApprovalAIAdvisor


class TriggerApprovalView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        org = request.user.created_organizations.first()  # TEMP
        data = request.data

        instance = ApprovalEngine.start_approval(
            organization=org,
            event=data["event"],
            entity_type=data["entity_type"],
            entity_id=data["entity_id"],
            scope_type=data.get("scope_type", "ORG"),
        )

        if instance is None:
            return Response(
                {"status": "AUTO_APPROVED"},
                status=status.HTTP_200_OK
            )

        return Response(
            ApprovalInstanceSerializer(instance).data,
            status=status.HTTP_201_CREATED
        )
class ApprovalDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        instance = ApprovalInstance.objects.get(pk=pk)
        return Response(ApprovalInstanceSerializer(instance).data)
class ApprovalInboxView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        instances = ApprovalInstance.objects.filter(status="PENDING")
        allowed = []

        for inst in instances:
            eligible = ApprovalEligibilityResolver.get_eligible_approvers(inst)
            if request.user in eligible:
                allowed.append(inst)

        return Response(
            ApprovalInstanceSerializer(allowed, many=True).data
        )
class ApprovalActionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk, action):
        instance = ApprovalInstance.objects.get(pk=pk)

        eligible = ApprovalEligibilityResolver.get_eligible_approvers(instance)
        if request.user not in eligible:
            return Response(
                {"error": "Not authorized"},
                status=status.HTTP_403_FORBIDDEN
            )

        ApprovalEngine.act_on_approval(
            instance=instance,
            actor_id=request.user.id,
            actor_type="HUMAN",
            action=action,
            remarks=request.data.get("remarks", "")
        )

        return Response(
            ApprovalInstanceSerializer(instance).data
        )
class CEODashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        # TEMP: CEO = org creator
        org = user.created_organizations.first()
        if not org:
            return Response(
                {"error": "Not authorized"},
                status=status.HTTP_403_FORBIDDEN
            )

        data = {
            "overview": ApprovalAnalyticsService.approval_overview(org),

            "stuck": ApprovalAnalyticsService.stuck_approvals(
                org, days=3
            ).values(
                "id", "entity_type", "created_at"
            ),

            "authority": ApprovalAnalyticsService.authority_concentration(org),

            # ✅ Aging heatmaps
            "aging": ApprovalAnalyticsService.approval_aging_buckets(org),

            # ✅ Step-level bottlenecks
            "aging_by_step": ApprovalAnalyticsService.aging_by_step(org),
        }

        return Response(data, status=status.HTTP_200_OK)

class BreakGlassOverrideView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        user = request.user

        # TEMP: CEO = org creator
        org = user.created_organizations.first()
        if not org:
            return Response(
                {"error": "Not authorized"},
                status=status.HTTP_403_FORBIDDEN
            )

        instance = ApprovalInstance.objects.get(pk=pk)

        data = request.data

        instance = BreakGlassEngine.invoke_override(
            instance=instance,
            user=user,
            action=data["action"],  # FORCE_APPROVE / FORCE_REJECT / SKIP_STEP
            justification=data["justification"],
            duration_minutes=data.get("duration_minutes", 60)
        )

        return Response(
            ApprovalInstanceSerializer(instance).data,
            status=status.HTTP_200_OK
        )
class CEOAIAdvisoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        org = user.created_organizations.first()

        if not org:
            return Response(
                {"error": "Not authorized"},
                status=status.HTTP_403_FORBIDDEN
            )

        analytics = {
            "overview": ApprovalAnalyticsService.approval_overview(org),
            "aging": ApprovalAnalyticsService.approval_aging_buckets(org),
            "aging_by_step": ApprovalAnalyticsService.aging_by_step(org),
            "authority": ApprovalAnalyticsService.authority_concentration(org),
            "stuck": list(
                ApprovalAnalyticsService.stuck_approvals(org, days=3)
            ),
        }

        context = ExecutiveContextBuilder.build(org, analytics)
        advisory = AIExecutiveSummarizer.summarize(context)

        return Response(
            {
                "context": context,
                "ai_advisory": advisory
            },
            status=status.HTTP_200_OK
        )

class CEOAINarrativeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        org = user.created_organizations.first()

        if not org:
            return Response(
                {"error": "Not authorized"},
                status=status.HTTP_403_FORBIDDEN
            )

        analytics = {
            "overview": ApprovalAnalyticsService.approval_overview(org),
            "aging": ApprovalAnalyticsService.approval_aging_buckets(org),
            "aging_by_step": list(
                ApprovalAnalyticsService.aging_by_step(org)
            ),
            "authority": list(
                ApprovalAnalyticsService.authority_concentration(org)
            ),
            "stuck": list(
                ApprovalAnalyticsService.stuck_approvals(org, days=3)
            ),
        }

        from .ai_context import ExecutiveContextBuilder
        context = ExecutiveContextBuilder.build(org, analytics)

        engine = AIExecutiveNarrativeEngine()
        narrative = engine.generate(context)

        return Response(
            {
                "context_snapshot": context,
                "ai_narrative": narrative
            },
            status=status.HTTP_200_OK
        )


class CEOBriefingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        org = user.created_organizations.first()

        if not org:
            return Response(
                {"error": "Not authorized"},
                status=status.HTTP_403_FORBIDDEN
            )

        current = ExecutiveBriefingService.capture_snapshot(org)
        previous = ExecutiveBriefingService.get_previous_snapshot(org)
        delta = ExecutiveBriefingService.compute_delta(current, previous)

        from .ai_context import ExecutiveContextBuilder
        context = ExecutiveContextBuilder.build(
            org,
            {
                "overview": current.overview,
                "aging": current.aging,
                "aging_by_step": current.aging_by_step,
                "authority": [],
                "stuck": [],
            }
        )

        briefing = AIExecutiveBriefingEngine.generate(context, delta)

        return Response(briefing, status=status.HTTP_200_OK)


class CEODepartmentIntelligenceView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        org = user.created_organizations.first()

        if not org:
            return Response(
                {"error": "Not authorized"},
                status=status.HTTP_403_FORBIDDEN
            )

        dept_data = DepartmentAnalyticsService.aging_by_department(org)
        ai_summary = AIDepartmentSummaryEngine.summarize(dept_data)

        return Response(
            {
                "department_aging": dept_data,
                "ai_summary": ai_summary
            },
            status=status.HTTP_200_OK
        )
class ApprovalAIAdviceView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        instance = ApprovalInstance.objects.get(pk=pk)
        advice = ApprovalAIAdvisor.assess(instance)
        return Response(advice)
class ApprovalTimelineView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        instance = ApprovalInstance.objects.get(pk=pk)

        actions = (
            ApprovalAction.objects
            .filter(approval_instance=instance)
            .order_by("created_at")
        )

        return Response({
            "approval_id": str(instance.id),
            "entity_type": instance.entity_type,
            "entity_id": instance.entity_id,
            "status": instance.status,
            "timeline": ApprovalActionSerializer(actions, many=True).data,
        })
