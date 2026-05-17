from pydantic import BaseModel, Field
from typing import List, Literal
from app.schemas.clause import RiskFinding


class ProcessingMetadata(BaseModel):
    model_used: str
    passes_executed: int
    chunks_processed: int
    total_tokens_used: int
    processing_time_ms: int


class TopConcern(BaseModel):
    clause_id: str
    title: str
    risk_level: Literal["critical", "high", "medium", "low"]
    risk_score: float
    summary: str


class NegotiationPriority(BaseModel):
    clause_id: str
    title: str
    priority: Literal["critical", "high", "medium"]
    suggestion: str


class RiskReport(BaseModel):
    document_name: str
    contract_type: str
    overall_risk_score: float = Field(..., ge=0.0, le=10.0)
    overall_risk_level: Literal["critical", "high", "medium", "low"]
    summary: str = Field(..., description="2-3 sentence plain English summary")
    total_clauses_analyzed: int
    flagged_clauses: int
    risk_findings: List[RiskFinding]
    top_concerns: List[TopConcern]
    negotiation_priorities: List[NegotiationPriority]
    metadata: ProcessingMetadata
