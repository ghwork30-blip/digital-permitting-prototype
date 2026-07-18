from __future__ import annotations

from models.permit_models import PermitSubmission
from rules.rule_engine import DEFAULT_RULE_PACK_ID, evaluate_service
from services.common import ServiceResult


def check_fire_safety_information(
    submission: PermitSubmission,
    rule_pack_id: str = DEFAULT_RULE_PACK_ID,
) -> ServiceResult:
    """Evaluate the configured fire_safety rule set."""
    return evaluate_service(submission, "fire_safety", rule_pack_id)
