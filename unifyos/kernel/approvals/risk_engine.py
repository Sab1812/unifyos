class RiskScoringEngine:
    """
    Computes risk score + explanation.
    AI-ready, safe default implementation.
    """

    @staticmethod
    def score(entity_type, entity_payload: dict):
        score = 0.0
        factors = []

        amount = entity_payload.get("amount", 0)

        if amount > 100000:
            score += 0.4
            factors.append("High transaction amount")

        if entity_payload.get("vendor_is_new"):
            score += 0.3
            factors.append("New vendor")

        if entity_payload.get("cross_border"):
            score += 0.3
            factors.append("Cross-border transaction")

        return min(score, 1.0), factors
