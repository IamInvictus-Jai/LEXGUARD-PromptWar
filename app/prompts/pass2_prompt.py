from typing import List
from app.schemas.clause import Clause


def build_clause_bundle(clause: Clause, all_clauses: List[Clause], definitions_ledger: dict[str, str]) -> dict:
    bundle = {
        "clause_id": clause.id,
        "clause_text": clause.raw_text,
        "section_reference": clause.section_reference,
        "category": clause.category,
    }

    if clause.defined_terms_used:
        bundle["defined_terms"] = {
            term: definitions_ledger.get(term, f"[Definition not found for: {term}]")
            for term in clause.defined_terms_used
        }

    if clause.references_clause_ids:
        referenced_clauses = []
        for ref_id in clause.references_clause_ids:
            ref_clause = next((c for c in all_clauses if c.id == ref_id), None)
            if ref_clause:
                referenced_clauses.append({
                    "id": ref_clause.id,
                    "title": ref_clause.title,
                    "text": ref_clause.raw_text[:500]
                })
        if referenced_clauses:
            bundle["referenced_clauses"] = referenced_clauses

    return bundle


def build_pass2_prompt(clause_bundles: List[dict], contract_type: str) -> str:
    prompt_parts = [
        "# PASS 2: RISK REASONING",
        "",
        f"Contract Type: {contract_type}",
        "",
        "Your task is to analyze each clause bundle below and produce a risk finding for each.",
        "",
        "Follow the Pass 2 Output schema exactly as specified in Section 5.2 of your system prompt.",
        "",
        "Analyze each clause independently. Use the industry benchmarks from Section 3 that match this contract type.",
        "",
        "## Clause Bundles:",
        "",
    ]

    for i, bundle in enumerate(clause_bundles, 1):
        prompt_parts.append(f"### Bundle {i}: {bundle['clause_id']}")
        prompt_parts.append("")
        prompt_parts.append(f"**Section**: {bundle['section_reference']}")
        prompt_parts.append(f"**Category**: {bundle['category']}")
        prompt_parts.append("")
        prompt_parts.append("**Clause Text**:")
        prompt_parts.append(f"```\n{bundle['clause_text']}\n```")
        prompt_parts.append("")

        if "defined_terms" in bundle:
            prompt_parts.append("**Defined Terms Used**:")
            for term, definition in bundle["defined_terms"].items():
                prompt_parts.append(f"- **{term}**: {definition}")
            prompt_parts.append("")

        if "referenced_clauses" in bundle:
            prompt_parts.append("**Referenced Clauses**:")
            for ref in bundle["referenced_clauses"]:
                prompt_parts.append(f"- **{ref['id']}** ({ref['title']}): {ref['text']}...")
            prompt_parts.append("")

        prompt_parts.append("---")
        prompt_parts.append("")

    prompt_parts.extend([
        "Output a JSON array of risk findings. No markdown fences. No explanatory text.",
    ])

    return "\n".join(prompt_parts)
