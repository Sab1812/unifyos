from kernel.approvals.models import ApprovalAction


class AuthorityDriftService:

    @staticmethod
    def detect(org):
        drift = []

        actions = ApprovalAction.objects.filter(
            approval_instance__policy__organization=org
        )

        for action in actions:
            meta = action.metadata or {}

            if meta.get("delegated_from"):
                drift.append({
                    "approval_id": action.approval_instance_id,
                    "actor": action.actor_id,
                    "delegated_from": meta["delegated_from"],
                    "action": action.action,
                })

        return drift
