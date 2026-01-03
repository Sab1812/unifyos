class ApprovalAIAdvisor:
    @staticmethod
    def assess(instance):
        signals = []

        if instance.context.get("risk_score", 0) > 70:
            signals.append("High computed risk score")

        if instance.current_step > 1:
            signals.append("Multi-step approval chain")

        if instance.policy.scope_type == "ORG":
            signals.append("Org-wide impact")

        risk_level = "LOW"
        if len(signals) >= 2:
            risk_level = "MEDIUM"
        if len(signals) >= 3:
            risk_level = "HIGH"

        return {
            "risk_level": risk_level,
            "confidence": min(0.4 + 0.2 * len(signals), 0.9),
            "signals": signals,
            "recommended_action": (
                "ESCALATE" if risk_level == "HIGH" else "PROCEED"
            )
        }
