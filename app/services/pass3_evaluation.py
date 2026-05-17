from typing import List
from app.integrations.gemini_client import GeminiClient
from app.prompts.skill_loader import load_skill_prompt
from app.prompts.pass3_prompt import build_pass3_prompt
from app.schemas.clause import Pass1Output, RiskFinding, Pass3Output, RefinedFinding
from app.core.config import settings
from app.core.logging import get_logger
from pydantic import ValidationError

logger = get_logger(__name__)


class Pass3EvaluationService:
    def __init__(self, llm_client: GeminiClient):
        self.llm_client = llm_client
        self.system_prompt = load_skill_prompt()

    async def evaluate_and_refine(
        self,
        pass1_output: Pass1Output,
        pass2_findings: List[RiskFinding]
    ) -> List[RefinedFinding]:
        if not settings.ENABLE_PASS3:
            logger.info("pass3_disabled_returning_pass2_findings")
            return self._convert_to_refined_findings(pass2_findings)

        if len(pass2_findings) < settings.PASS3_MIN_FLAGGED_CLAUSES:
            logger.info(
                "pass3_skipped_insufficient_flagged_clauses",
                flagged_count=len(pass2_findings),
                threshold=settings.PASS3_MIN_FLAGGED_CLAUSES
            )
            return self._convert_to_refined_findings(pass2_findings)

        logger.info("pass3_evaluating", findings_count=len(pass2_findings))

        user_prompt = build_pass3_prompt(
            pass1_output.clauses,
            pass2_findings,
            pass1_output.contract_type
        )

        response_json = await self.llm_client.generate_json(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt
        )

        try:
            pass3_output = Pass3Output(**response_json)

            all_refined = pass3_output.refined_findings + pass3_output.newly_flagged_clauses

            logger.info(
                "pass3_completed",
                refined_count=len(pass3_output.refined_findings),
                newly_flagged_count=len(pass3_output.newly_flagged_clauses),
                adjustments=pass3_output.evaluation_summary.findings_adjusted
            )

            return all_refined

        except ValidationError as e:
            logger.error("pass3_validation_failed_falling_back_to_pass2", error=str(e))
            return self._convert_to_refined_findings(pass2_findings)

    def _convert_to_refined_findings(self, findings: List[RiskFinding]) -> List[RefinedFinding]:
        return [
            RefinedFinding(
                **finding.model_dump(),
                adjustment_reason=None
            )
            for finding in findings
        ]
