from django.db import transaction
from django.utils import timezone

from .conditions import ConditionEvaluator
from .models import (
    ApprovalPolicy,
    ApprovalStep,
    ApprovalCondition,
    ApprovalInstance,
    ApprovalAction,
)
from .risk_service import RiskAssessmentService
from kernel.rbac.models import Delegation


class ApprovalEngine:
    """
    Core approval execution engine.

    Enforces:
    - Approval constitution
    - Conditional steps
    - AI risk assessment
    - Delegation & continuity
    - Audit-grade execution
    """

    # ------------------------------------------------------------------
    # START APPROVAL (PHASE 9 + CONDITIONS)
    # ------------------------------------------------------------------
    @staticmethod
    def start_approval(
        *,
        organization,
        event,
        entity_type,
        entity_id,
        scope_type,
        context=None,
    ):
        """
        Triggered when a governed event occurs.
        """

        policy = ApprovalPolicy.objects.filter(
            organization=organization,
            trigger_event=event,
            scope_type=scope_type,
            is_active=True,
        ).first()

        # No policy → auto-approve
        if not policy:
            return None

        context = context or {}

        with transaction.atomic():
            # 1️⃣ AI RISK ASSESSMENT (AUDITED)
            risk = RiskAssessmentService.assess(
                organization,
                entity_type,
                entity_id,
                context,
            )

            # Inject risk into evaluation context
            context["risk_score"] = risk.risk_score

            # 2️⃣ CREATE APPROVAL INSTANCE
            instance = ApprovalInstance.objects.create(
                policy=policy,
                entity_type=entity_type,
                entity_id=entity_id,
                status="PENDING",
                current_step=1,
            )

            # 3️⃣ FETCH BASE STEPS
            base_steps = list(
                ApprovalStep.objects
                .filter(policy=policy)
                .order_by("sequence")
            )
            base_count = len(base_steps)

            # 4️⃣ EVALUATE CONDITIONS (RISK-AWARE)
            conditions = ApprovalCondition.objects.filter(policy=policy)
            injected_conditions = []

            for condition in conditions:
                if ConditionEvaluator.evaluate(condition, context):
                    injected_conditions.append(condition)

            # 5️⃣ INJECT CONDITIONAL STEPS AFTER BASE STEPS
            for idx, cond in enumerate(injected_conditions, start=1):
                ApprovalStep.objects.create(
                    policy=policy,
                    sequence=base_count + idx,
                    approver_type=cond.inject_approver_type,
                    approver_id=cond.inject_approver_id,
                )

        return instance

    # ------------------------------------------------------------------
    # GET CURRENT STEP
    # ------------------------------------------------------------------
    @staticmethod
    def get_current_step(instance: ApprovalInstance):
        """
        Fetch current approval step definition.
        """
        return ApprovalStep.objects.filter(
            policy=instance.policy,
            sequence=instance.current_step,
        ).first()

    # ------------------------------------------------------------------
    # ACT ON APPROVAL (PHASE 13.2 — DELEGATION AWARE)
    # ------------------------------------------------------------------
    @staticmethod
    def act_on_approval(
        *,
        instance: ApprovalInstance,
        actor_id,
        actor_type,
        action,
        remarks="",
    ):
        """
        Perform an approve or reject action.
        Records delegation context if applicable.
        """

        if instance.status != "PENDING":
            raise ValueError("Approval already completed")

        current_step = ApprovalEngine.get_current_step(instance)

        if not current_step:
            raise ValueError("Invalid approval state")

        with transaction.atomic():
            # 1️⃣ CHECK DELEGATION (ACTING ON BEHALF OF)
            acting_on_behalf_of = None
            now = timezone.now()

            delegation = Delegation.objects.filter(
                organization=instance.policy.organization,
                to_user_id=actor_id,
                is_active=True,
                start_at__lte=now,
                end_at__gte=now,
            ).first()

            if delegation:
                acting_on_behalf_of = delegation.from_user_id

            # 2️⃣ RECORD ACTION (AUDIT-GRADE)
            ApprovalAction.objects.create(
                approval_instance=instance,
                actor_id=actor_id,
                actor_type=actor_type,
                action=action,
                remarks=remarks,
                metadata={
                    "delegated_from": acting_on_behalf_of
                } if acting_on_behalf_of else None,
            )

            # 3️⃣ HANDLE REJECTION
            if action == "REJECTED":
                instance.status = "REJECTED"
                instance.save()
                return instance

            # 4️⃣ MOVE TO NEXT STEP OR COMPLETE
            next_step_exists = ApprovalStep.objects.filter(
                policy=instance.policy,
                sequence=instance.current_step + 1,
            ).exists()

            if next_step_exists:
                instance.current_step += 1
            else:
                instance.status = "APPROVED"

            instance.save()

        return instance
