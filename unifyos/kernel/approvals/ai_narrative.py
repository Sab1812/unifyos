from .ai_prompt import ExecutiveNarrativePrompt
from .llm_adapter import LLMAdapter


class AIExecutiveNarrativeEngine:
    """
    Generates grounded executive narratives using LLMs.
    """

    def __init__(self):
        self.llm = LLMAdapter()

    def generate(self, context: dict) -> dict:
        prompt = ExecutiveNarrativePrompt.build(context)
        narrative = self.llm.generate(prompt)

        return {
            "narrative": narrative,
            "confidence": "MEDIUM",
            "explainability": "All statements derived from approval metrics.",
            "disclaimer": "Narrative is advisory only. Decisions remain with leadership."
        }
