class ExecutiveContextBuilder:
    """
    Builds a structured context for AI executive reasoning.
    """

    @staticmethod
    def build(org, analytics):
        return {
            "org_name": org.name,
            "overview": analytics["overview"],
            "aging": analytics["aging"],
            "aging_by_step": list(analytics["aging_by_step"]),
            "authority": list(analytics["authority"]),
            "stuck_count": len(analytics["stuck"]),
            "risk_signals": {
                "critical_aging": analytics["aging"]["7_plus_days"] > 0,
                "step_bottleneck": any(
                    s["count"] > 5 for s in analytics["aging_by_step"]
                ),
            },
        }
