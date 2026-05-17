import time
from typing import List
from app.integrations.gemini_client import GeminiClient
from app.services.document_parser import DocumentParser
from app.services.chunker import SmartChunker
from app.services.pass1_extraction import Pass1ExtractionService
from app.services.pass2_reasoning import Pass2ReasoningService
from app.services.pass3_evaluation import Pass3EvaluationService
from app.schemas.report import RiskReport, ProcessingMetadata, TopConcern, NegotiationPriority
from app.schemas.clause import RefinedFinding
from app.core.logging import get_logger
from app.core.config import settings

logger = get_logger(__name__)


class AnalysisPipeline:
    def __init__(self):
        self.llm_client = GeminiClient()
        self.parser = DocumentParser()
        self.chunker = SmartChunker()
        self.pass1_service = Pass1ExtractionService(self.llm_client)
        self.pass2_service = Pass2ReasoningService(self.llm_client)
        self.pass3_service = Pass3EvaluationService(self.llm_client)

    async def analyze_document(
        self,
        file_content: bytes,
        content_type: str,
        filename: str
    ) -> RiskReport:
        start_time = time.time()
        total_tokens = 0

        logger.info("pipeline_started", filename=filename)

        raw_text = await self.parser.parse(file_content, content_type, filename)
        logger.info("document_parsed", filename=filename, text_length=len(raw_text))

        chunks = self.chunker.chunk(raw_text)
        logger.info("document_chunked", filename=filename, num_chunks=len(chunks))

        pass1_output = await self.pass1_service.extract_clauses(chunks, filename)
        logger.info(
            "pass1_completed",
            clauses_extracted=len(pass1_output.clauses),
            contract_type=pass1_output.contract_type
        )

        pass2_findings = await self.pass2_service.analyze_risks(pass1_output)
        logger.info("pass2_completed", findings_count=len(pass2_findings))

        refined_findings = await self.pass3_service.evaluate_and_refine(
            pass1_output,
            pass2_findings
        )
        logger.info("pass3_completed", refined_findings_count=len(refined_findings))

        overall_risk_score = self._calculate_overall_risk_score(refined_findings)
        overall_risk_level = self._map_risk_level(overall_risk_score)

        summary = self._generate_summary(
            pass1_output.contract_type,
            overall_risk_level,
            len(refined_findings),
            refined_findings
        )

        top_concerns = self._extract_top_concerns(refined_findings)
        negotiation_priorities = self._extract_negotiation_priorities(refined_findings)

        processing_time_ms = int((time.time() - start_time) * 1000)

        passes_executed = 2
        if len(pass2_findings) >= settings.PASS3_MIN_FLAGGED_CLAUSES and settings.ENABLE_PASS3:
            passes_executed = 3

        metadata = ProcessingMetadata(
            model_used=settings.GEMINI_MODEL,
            passes_executed=passes_executed,
            chunks_processed=len(chunks),
            total_tokens_used=total_tokens,
            processing_time_ms=processing_time_ms
        )

        report = RiskReport(
            document_name=filename,
            contract_type=pass1_output.contract_type,
            overall_risk_score=overall_risk_score,
            overall_risk_level=overall_risk_level,
            summary=summary,
            total_clauses_analyzed=len(pass1_output.clauses),
            flagged_clauses=len(refined_findings),
            risk_findings=refined_findings,
            top_concerns=top_concerns,
            negotiation_priorities=negotiation_priorities,
            metadata=metadata
        )

        logger.info(
            "pipeline_completed",
            filename=filename,
            overall_risk_score=overall_risk_score,
            flagged_clauses=len(refined_findings),
            processing_time_ms=processing_time_ms
        )

        return report

    def _calculate_overall_risk_score(self, findings: List[RefinedFinding]) -> float:
        if not findings:
            return 1.0

        scores = [f.risk_score for f in findings]
        max_score = max(scores)
        mean_score = sum(scores) / len(scores)

        critical_high_count = len([f for f in findings if f.risk_level in ["critical", "high"]])
        concentration_factor = (critical_high_count / len(findings)) * 10

        overall = (0.5 * max_score) + (0.3 * mean_score) + (0.2 * concentration_factor)

        overall = max(1.0, min(10.0, overall))
        return round(overall, 1)

    def _map_risk_level(self, score: float) -> str:
        if score >= 8.5:
            return "critical"
        elif score >= 6.5:
            return "high"
        elif score >= 4.0:
            return "medium"
        else:
            return "low"

    def _generate_summary(
        self,
        contract_type: str,
        risk_level: str,
        flagged_count: int,
        findings: List[RefinedFinding]
    ) -> str:
        if flagged_count == 0:
            return f"This {contract_type} contract appears to be fair and balanced with no significant risk factors identified."

        critical_count = len([f for f in findings if f.risk_level == "critical"])
        high_count = len([f for f in findings if f.risk_level == "high"])

        if risk_level == "critical":
            return f"This {contract_type} contract contains {critical_count} critical and {high_count} high-risk clauses that significantly favor the drafting party. Immediate legal review and negotiation strongly recommended."
        elif risk_level == "high":
            return f"This {contract_type} contract contains {flagged_count} flagged clauses with {high_count} high-risk provisions that deviate from industry standards. Strong negotiation recommended before signing."
        elif risk_level == "medium":
            return f"This {contract_type} contract contains {flagged_count} clauses with moderate risk factors. Review and negotiation advisable on key provisions."
        else:
            return f"This {contract_type} contract is largely standard with {flagged_count} minor concerns worth noting."

    def _extract_top_concerns(self, findings: List[RefinedFinding]) -> List[TopConcern]:
        sorted_findings = sorted(findings, key=lambda f: f.risk_score, reverse=True)

        return [
            TopConcern(
                clause_id=f.clause_id,
                title=f.clause_id.replace("_", " ").title(),
                risk_level=f.risk_level,
                risk_score=f.risk_score,
                summary=f.plain_english_explanation[:200]
            )
            for f in sorted_findings[:5]
        ]

    def _extract_negotiation_priorities(self, findings: List[RefinedFinding]) -> List[NegotiationPriority]:
        critical_high = [f for f in findings if f.risk_level in ["critical", "high"]]
        sorted_findings = sorted(critical_high, key=lambda f: f.risk_score, reverse=True)

        return [
            NegotiationPriority(
                clause_id=f.clause_id,
                title=f.clause_id.replace("_", " ").title(),
                priority="critical" if f.risk_level == "critical" else "high",
                suggestion=f.negotiation_suggestion
            )
            for f in sorted_findings[:5]
        ]
