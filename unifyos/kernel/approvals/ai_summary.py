class AIExecutiveSummarizer:
    """
    Generates executive-level advisory summaries.
    NO authority. NO actions.
    """

    @staticmethod
    def summarize(context):
        summary = []
        recommendations = []

        # Core health
        pending = context["overview"]["pending"]
        critical = context["aging"]["7_plus_days"]

        if critical > 0:
            summary.append(
                f"{critical} approvals have been pending for over 7 days, "
                "indicating critical operational risk."
            )
            recommendations.append(
                "Review long-pending approvals and consider escalation."
            )

        if context["risk_signals"]["step_bottleneck"]:
            summary.append(
                "A specific approval step shows unusually high load, "
                "suggesting a structural bottleneck."
            )
            recommendations.append(
                "Investigate role or step-level delegation to reduce delays."
            )

        if pending == 0:
            summary.append(
                "No pending approvals detected. Decision flow is healthy."
            )

        return {
            "summary": summary,
            "recommendations": recommendations,
            "confidence": "HIGH",
            "disclaimer": "Advisory only. Final decisions remain with leadership.",
        }
