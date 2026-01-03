class AIDepartmentSummaryEngine:
    """
    Generates advisory summaries per department.
    """

    @staticmethod
    def summarize(department_data: dict):
        insights = []

        for dept, count in department_data.items():
            if count > 5:
                insights.append(
                    f"{dept} department has {count} pending approvals, "
                    "indicating potential capacity or process bottlenecks."
                )

        if not insights:
            insights.append(
                "No department-level approval bottlenecks detected."
            )

        return {
            "insights": insights,
            "confidence": "MEDIUM",
            "disclaimer": "Advisory only. Organizational decisions remain human-led."
        }

