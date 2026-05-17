from typing import List
from app.schemas.clause import Clause, RiskFinding


def build_pass3_prompt(
    pass1_clauses: List[Clause],
    pass2_findings: List[RiskFinding],
    contract_type: str
) -> str:
    prompt_parts = [
        "# PASS 3: SELF-EVALUATION AND REFINEMENT",
        "",
        f"Contract Type: {contract_type}",
        "",
        "Your task is to review the Pass 2 risk findings against the original clause list from Pass 1.",
        "",
        "Follow the Pass 3 Output schema exactly as specified in Section 5.3 of your system prompt.",
        "",
        "Apply the Pass 3 Evaluation Criteria:",
        "1. Coverage — did Pass 2 miss any risky clauses?",
        "2. Consistency — are severity scores calibrated?",
        "3. Clarity — are explanations understandable to non-lawyers?",
        "4. Grounding — do claims trace to actual clause text?",
        "5. Completeness — does every finding have a specific negotiation suggestion?",
        "",
        "## Original Clauses from Pass 1:",
        "",
    ]

    for clause in pass1_clauses:
        if clause.initial_risk_signal != "none":
            prompt_parts.append(f"- **{clause.id}**: {clause.title} (Signal: {clause.initial_risk_signal})")

    prompt_parts.append("")
    prompt_parts.append(f"Total clauses with risk signals: {len([c for c in pass1_clauses if c.initial_risk_signal != 'none'])}")
    prompt_parts.append("")
    prompt_parts.append("## Pass 2 Risk Findings:")
    prompt_parts.append("")
    prompt_parts.append("```json")
    prompt_parts.append(str([f.model_dump() for f in pass2_findings]))
    prompt_parts.append("```")
    prompt_parts.append("")
    prompt_parts.append("---")
    prompt_parts.append("")
    prompt_parts.append("Output valid JSON only. No markdown fences. No explanatory text.")

    return "\n".join(prompt_parts)
