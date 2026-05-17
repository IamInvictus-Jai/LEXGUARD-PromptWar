from typing import List
from app.integrations.gemini_client import GeminiClient
from app.prompts.skill_loader import load_skill_prompt
from app.prompts.pass2_prompt import build_pass2_prompt, build_clause_bundle
from app.schemas.clause import Pass1Output, RiskFinding
from app.core.logging import get_logger
from pydantic import ValidationError

logger = get_logger(__name__)


class Pass2ReasoningService:
    def __init__(self, llm_client: GeminiClient):
        self.llm_client = llm_client
        self.system_prompt = load_skill_prompt()

    async def analyze_risks(self, pass1_output: Pass1Output) -> List[RiskFinding]:
        flagged_clauses = [
            c for c in pass1_output.clauses
            if c.initial_risk_signal in ["low", "medium", "high", "critical"]
        ]

        if not flagged_clauses:
            logger.info("no_flagged_clauses_skipping_pass2")
            return []

        logger.info(
            "pass2_analyzing_clauses",
            total_clauses=len(pass1_output.clauses),
            flagged_clauses=len(flagged_clauses)
        )

        clause_bundles = [
            build_clause_bundle(
                clause,
                pass1_output.clauses,
                pass1_output.definitions_ledger
            )
            for clause in flagged_clauses
        ]

        user_prompt = build_pass2_prompt(
            clause_bundles,
            pass1_output.contract_type
        )

        response_json = await self.llm_client.generate_json(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt
        )

        if isinstance(response_json, dict) and "findings" in response_json:
            findings_data = response_json["findings"]
        elif isinstance(response_json, list):
            findings_data = response_json
        else:
            logger.error("unexpected_pass2_response_format", response_type=type(response_json))
            raise ValueError("Pass 2 response must be a list or dict with 'findings' key")

        try:
            findings = [RiskFinding(**finding) for finding in findings_data]
            logger.info("pass2_completed", findings_count=len(findings))
            return findings
        except ValidationError as e:
            logger.error("pass2_validation_failed", error=str(e))
            raise
