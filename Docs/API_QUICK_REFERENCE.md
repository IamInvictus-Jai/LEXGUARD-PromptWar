# LexGuard API — Quick Reference Card

## Base URL
```
http://localhost:8000
```

---

## Endpoints

### 🏥 Health Check
```http
GET /api/health
```
**Response**: `{ "status": "ok", "app": "LexGuard", "version": "1.0.0" }`

---

### 📄 Analyze Contract
```http
POST /api/v1/analyze
Content-Type: multipart/form-data

file: <PDF or DOCX>
```

**Response**: [RiskReport](#risk-report-structure)

---

## Quick Examples

### cURL
```bash
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -F "file=@contract.pdf"
```

### Python
```python
import requests
response = requests.post(
    "http://localhost:8000/api/v1/analyze",
    files={"file": open("contract.pdf", "rb")}
)
print(response.json())
```

### JavaScript
```javascript
const formData = new FormData();
formData.append('file', file);
fetch('http://localhost:8000/api/v1/analyze', {
  method: 'POST',
  body: formData
}).then(r => r.json()).then(console.log);
```

---

## Risk Report Structure

```json
{
  "document_name": "string",
  "contract_type": "employment|saas|vendor|rental|...",
  "overall_risk_score": 7.7,
  "overall_risk_level": "critical|high|medium|low",
  "summary": "string",
  "total_clauses_analyzed": 18,
  "flagged_clauses": 16,
  "risk_findings": [
    {
      "clause_id": "clause_8",
      "risk_level": "critical|high|medium|low",
      "risk_score": 9.5,
      "risk_categories": ["financial", "termination"],
      "plain_english_explanation": "string",
      "real_world_implication": "string",
      "benchmark_comparison": "string",
      "deviation_magnitude": "extreme|significant|moderate|minor|none",
      "negotiation_suggestion": "string",
      "affected_party": "client|employee|user|...",
      "confidence": "high|medium|low",
      "reasoning_chain": "string"
    }
  ],
  "top_concerns": [...],
  "negotiation_priorities": [...],
  "metadata": {
    "model_used": "gemini-2.5-flash-lite",
    "passes_executed": 3,
    "chunks_processed": 1,
    "total_tokens_used": 36000,
    "processing_time_ms": 59014
  }
}
```

---

## Risk Levels

| Level | Score | Description |
|-------|-------|-------------|
| **critical** | 8.5-10.0 | Severe harm, immediate action needed |
| **high** | 6.5-8.4 | Materially unfavorable, strong negotiation |
| **medium** | 4.0-6.4 | Somewhat one-sided, negotiation advisable |
| **low** | 1.0-3.9 | Standard or slightly unfavorable |

---

## Risk Categories

| Code | Description |
|------|-------------|
| `ip` | Intellectual Property |
| `noncompete` | Non-compete restrictions |
| `termination` | Termination conditions |
| `liability` | Liability & indemnification |
| `privacy` | Data & privacy |
| `financial` | Payment & pricing |
| `confidentiality` | NDA & confidentiality |
| `dispute` | Arbitration & disputes |
| `employment` | Employment terms |
| `scope` | Scope & deliverables |
| `warranties` | Warranties & disclaimers |
| `exit` | Force majeure & exit |
| `regulatory` | Compliance & regulatory |

---

## Contract Types

`employment` • `saas` • `vendor` • `rental` • `insurance` • `privacy_policy` • `nda` • `freelance` • `partnership` • `loan` • `other`

---

## Error Codes

| Code | Meaning |
|------|---------|
| `400` | Bad Request (invalid file type) |
| `413` | File too large (> 50MB) |
| `500` | Internal error (LLM/processing) |
| `503` | Service unavailable |

---

## File Limits

- **Max Size**: 50 MB (configurable)
- **Formats**: PDF, DOCX
- **OCR**: Automatic for scanned PDFs

---

## Processing Time

| Document Size | Expected Time |
|---------------|---------------|
| 1-10 pages | 5-15 seconds |
| 11-50 pages | 15-45 seconds |
| 51-100 pages | 45-90 seconds |
| 100+ pages | 90-180 seconds |

*OCR adds 2-5x processing time*

---

## Interactive Docs

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Configuration

Set in `.env`:

```bash
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.5-flash-lite
MAX_FILE_SIZE_MB=50
ENABLE_PASS3=True
DEBUG=False
```

---

## Testing

```bash
# Health check
curl http://localhost:8000/api/health

# Analyze contract
python test_api.py contract.pdf

# Or use Swagger UI
open http://localhost:8000/docs
```

---

**Full Documentation**: [API_REFERENCE.md](API_REFERENCE.md)  
**Troubleshooting**: [TROUBLESHOOTING.md](TROUBLESHOOTING.md)  
**Quick Start**: [QUICKSTART.md](QUICKSTART.md)
