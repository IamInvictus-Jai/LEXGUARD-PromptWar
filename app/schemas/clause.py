from pydantic import BaseModel, Field
from typing import List, Literal


class Clause(BaseModel):
    id: str = Field(..., description="Unique clause identifier")
    title: str = Field(..., description="Descriptive title")
    section_reference: str = Field(..., description="Section reference from contract")
    raw_text: str = Field(..., description="Verbatim clause text")
    category: str = Field(default="other", description="Risk category code")
    subcategory: str | None = Field(None, description="Optional subcategory")
    defined_terms_used: List[str] = Field(default_factory=list)
    references_clause_ids: List[str] = Field(default_factory=list)
    modifies_clause_ids: List[str] = Field(default_factory=list)
    exception_to: str | None = None
    initial_risk_signal: Literal["critical", "high", "medium", "low", "none"] = Field(
        default="none", description="Preliminary risk signal"
    )
    extraction_notes: str | None = None


class Pass1Output(BaseModel):
    contract_type: Literal[
        "employment",
        "saas",
        "vendor",
        "rental",
        "insurance",
        "privacy_policy",
        "nda",
        "freelance",
        "partnership",
        "loan",
        "other"
    ]
    contract_type_confidence: Literal["high", "medium", "low"]
    parties_identified: dict[str, str] = Field(
        ..., description="Drafting party and affected party"
    )
    total_sections_found: int
    clauses: List[Clause]
    definitions_ledger: dict[str, str] = Field(
        default_factory=dict, description="Defined terms and their definitions"
    )
    missing_standard_clauses: List[str] = Field(default_factory=list)


class RiskFinding(BaseModel):
    clause_id: str
    risk_level: Literal["critical", "high", "medium", "low"]
    risk_score: float = Field(..., ge=1.0, le=10.0)
    risk_categories: List[str]
    plain_english_explanation: str
    real_world_implication: str
    benchmark_comparison: str
    deviation_magnitude: Literal["none", "minor", "moderate", "significant", "extreme"]
    negotiation_suggestion: str
    affected_party: str
    confidence: Literal["high", "medium", "low"]
    reasoning_chain: str


class Pass2Output(BaseModel):
    findings: List[RiskFinding]


class EvaluationSummary(BaseModel):
    clauses_reviewed: int
    findings_adjusted: int
    missed_clauses_added: int
    severity_changes: int
    hallucination_flags: int


class RefinedFinding(RiskFinding):
    adjustment_reason: str | None = None


class Pass3Output(BaseModel):
    evaluation_summary: EvaluationSummary
    refined_findings: List[RefinedFinding]
    newly_flagged_clauses: List[RefinedFinding]
    global_observations: str
