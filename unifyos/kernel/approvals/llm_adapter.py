class LLMAdapter:
    """
    Pluggable LLM interface (OpenAI / Azure / Local).
    """

    def generate(self, prompt: str) -> str:
        """
        Replace this with real LLM call.
        """
        # TEMP: deterministic stub (safe for now)
        return (
            "Approval activity shows moderate operational risk. "
            "Several approvals have exceeded acceptable aging thresholds, "
            "primarily at mid-level approval steps. "
            "Authority load appears concentrated, suggesting delegation or "
            "process rebalancing may reduce delays."
        )
