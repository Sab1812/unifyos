from .models import RiskAssessment
from .risk_engine import RiskScoringEngine


class RiskAssessmentService:
    """
    Generates and stores risk assessments.
    """

    @staticmethod
    def assess(org, entity_type, entity_id, payload):
        score, factors = RiskScoringEngine.score(
            entity_type, payload
        )

        return RiskAssessment.objects.create(
            organization=org,
            entity_type=entity_type,
            entity_id=entity_id,
            risk_score=score,
            risk_factors=factors,
            generated_by="RULE"
        )
