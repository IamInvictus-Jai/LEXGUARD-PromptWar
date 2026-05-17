from typing import List
from app.integrations.gemini_client import GeminiClient
from app.prompts.skill_loader import load_skill_prompt
from app.prompts.pass1_prompt import build_pass1_prompt
from app.schemas.clause import Pass1Output, Clause
from app.core.logging import get_logger
from pydantic import ValidationError

logger = get_logger(__name__)


class Pass1ExtractionService:
    def __init__(self, llm_client: GeminiClient):
        self.llm_client = llm_client
        self.system_prompt = load_skill_prompt()

    async def extract_clauses(
        self,
        chunks: List[str],
        document_name: str
    ) -> Pass1Output:
        if len(chunks) == 1:
            logger.info("pass1_single_chunk", document=document_name)
            return await self._process_single_chunk(chunks[0])
        else:
            logger.info("pass1_multiple_chunks", document=document_name, num_chunks=len(chunks))
            return await self._process_multiple_chunks(chunks)

    async def _process_single_chunk(self, chunk: str) -> Pass1Output:
        user_prompt = build_pass1_prompt(chunk)

        response_json = await self.llm_client.generate_json(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt
        )

        try:
            return Pass1Output(**response_json)
        except ValidationError as e:
            logger.error("pass1_validation_failed", error=str(e), response_preview=str(response_json)[:500])
            
            # Try to fix common issues
            fixed_json = self._fix_pass1_response(response_json)
            if fixed_json:
                try:
                    return Pass1Output(**fixed_json)
                except ValidationError:
                    pass
            
            raise

    async def _process_multiple_chunks(self, chunks: List[str]) -> Pass1Output:
        definitions_ledger = {}
        all_clauses = []
        contract_type = None
        contract_type_confidence = None
        parties_identified = {}
        total_sections = 0
        missing_clauses_set = set()

        for i, chunk in enumerate(chunks):
            logger.info("processing_chunk", chunk_index=i + 1, total_chunks=len(chunks))

            user_prompt = build_pass1_prompt(
                chunk,
                definitions_ledger if definitions_ledger else None
            )

            response_json = await self.llm_client.generate_json(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt
            )

            try:
                chunk_output = Pass1Output(**response_json)
            except ValidationError as e:
                logger.error("chunk_validation_failed", chunk_index=i + 1, error=str(e))
                
                # Try to fix common issues
                fixed_json = self._fix_pass1_response(response_json)
                if fixed_json:
                    try:
                        chunk_output = Pass1Output(**fixed_json)
                        logger.info("chunk_validation_recovered", chunk_index=i + 1)
                    except ValidationError:
                        raise
                else:
                    raise

            if i == 0:
                contract_type = chunk_output.contract_type
                contract_type_confidence = chunk_output.contract_type_confidence
                parties_identified = chunk_output.parties_identified

            definitions_ledger.update(chunk_output.definitions_ledger)

            all_clauses.extend(chunk_output.clauses)

            total_sections += chunk_output.total_sections_found

            missing_clauses_set.update(chunk_output.missing_standard_clauses)

        all_clauses = self._deduplicate_clauses(all_clauses)

        return Pass1Output(
            contract_type=contract_type,
            contract_type_confidence=contract_type_confidence,
            parties_identified=parties_identified,
            total_sections_found=total_sections,
            clauses=all_clauses,
            definitions_ledger=definitions_ledger,
            missing_standard_clauses=list(missing_clauses_set)
        )

    def _deduplicate_clauses(self, clauses: List[Clause]) -> List[Clause]:
        seen_texts = set()
        unique_clauses = []

        for clause in clauses:
            normalized_text = clause.raw_text.strip().lower()
            if normalized_text not in seen_texts:
                seen_texts.add(normalized_text)
                unique_clauses.append(clause)

        logger.info(
            "clauses_deduplicated",
            original_count=len(clauses),
            unique_count=len(unique_clauses)
        )

        return unique_clauses

    def _fix_pass1_response(self, response_json: dict) -> dict | None:
        """Attempt to fix common validation issues in Pass 1 response."""
        try:
            if "clauses" not in response_json:
                return None
            
            fixed = response_json.copy()
            
            for clause in fixed["clauses"]:
                # Fix None category
                if clause.get("category") is None or clause.get("category") == "":
                    clause["category"] = "other"
                
                # Fix None initial_risk_signal
                if clause.get("initial_risk_signal") is None or clause.get("initial_risk_signal") == "":
                    clause["initial_risk_signal"] = "none"
                
                # Ensure lists are not None
                if clause.get("defined_terms_used") is None:
                    clause["defined_terms_used"] = []
                if clause.get("references_clause_ids") is None:
                    clause["references_clause_ids"] = []
                if clause.get("modifies_clause_ids") is None:
                    clause["modifies_clause_ids"] = []
            
            # Ensure definitions_ledger is not None
            if fixed.get("definitions_ledger") is None:
                fixed["definitions_ledger"] = {}
            
            # Ensure missing_standard_clauses is not None
            if fixed.get("missing_standard_clauses") is None:
                fixed["missing_standard_clauses"] = []
            
            logger.info("pass1_response_fixed", fixes_applied=True)
            return fixed
            
        except Exception as e:
            logger.error("pass1_fix_failed", error=str(e))
            return None
