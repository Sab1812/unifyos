from .ai_narrative import AIExecutiveNarrativeEngine


class AIExecutiveBriefingEngine:
    """
    Generates scheduled executive briefings.
    """

    @staticmethod
    def generate(context, delta):
        engine = AIExecutiveNarrativeEngine()
        narrative = engine.generate(context)

        return {
            "headline": "Daily Executive Briefing",
            "delta": delta,
            "narrative": narrative,
            "disclaimer": "Advisory only. Final decisions remain with leadership."
        }
