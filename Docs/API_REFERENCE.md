# LexGuard API Reference

**Version**: 1.0.0  
**Base URL**: `http://localhost:8000` (development)  
**Content-Type**: `application/json` (responses), `multipart/form-data` (file uploads)

---

## Table of Contents

1. [Authentication](#authentication)
2. [Endpoints](#endpoints)
   - [Health Check](#get-apihealth)
   - [Analyze Contract](#post-apiv1analyze)
3. [Data Models](#data-models)
4. [Error Codes](#error-codes)
5. [Rate Limits](#rate-limits)
6. [Examples](#examples)

---

## Authentication

**Current Version**: No authentication required (development)

**Production**: Will require API key authentication via `X-API-Key` header.

---

## Endpoints

### GET `/api/health`

Health check endpoint to verify the API is running and configured correctly.

#### Request

```http
GET /api/health HTTP/1.1
Host: localhost:8000
```

#### Response

**Status**: `200 OK`

```json
{
  "status": "ok",
  "app": "LexGuard",
  "version": "1.0.0",
  "model": "gemini-2.5-flash-lite"
}
```

#### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `status` | string | API status (`"ok"` or `"error"`) |
| `app` | string | Application name |
| `version` | string | API version |
| `model` | string | LLM model being used |

#### Example

```bash
curl http://localhost:8000/api/health
```

---

### POST `/api/v1/analyze`

Analyzes a legal contract document and returns a comprehensive risk report.

#### Request

```http
POST /api/v1/analyze HTTP/1.1
Host: localhost:8000
Content-Type: multipart/form-data

file: <binary data>
```

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `file` | file | Yes | Contract document (PDF or DOCX) |

#### Supported File Types

- `application/pdf` — PDF documents (text-based or scanned)
- `application/vnd.openxmlformats-officedocument.wordprocessingml.document` — Microsoft Word (.docx)

#### File Size Limits

- **Default**: 50 MB
- **Configurable**: Set `MAX_FILE_SIZE_MB` in `.env`

#### Response

**Status**: `200 OK`

```json
{
  "document_name": "Contract.pdf",
  "contract_type": "vendor",
  "overall_risk_score": 7.7,
  "overall_risk_level": "high",
  "summary": "This vendor contract contains 16 flagged clauses with 3 high-risk provisions that deviate from industry standards. Strong negotiation recommended before signing.",
  "total_clauses_analyzed": 18,
  "flagged_clauses": 16,
  "risk_findings": [
    {
      "clause_id": "clause_8",
      "risk_level": "critical",
      "risk_score": 9.5,
      "risk_categories": ["financial"],
      "plain_english_explanation": "The contract automatically renews for another year unless you give 90 days' notice before the end of the current term...",
      "real_world_implication": "You could be locked into a contract for multiple years with significant, unchecked price increases...",
      "benchmark_comparison": "Industry norms for auto-renewal typically require clearer notice to the customer (e.g., 30-60 days before renewal)...",
      "deviation_magnitude": "extreme",
      "negotiation_suggestion": "Negotiate for a shorter notice period for non-renewal (e.g., 30-60 days)...",
      "affected_party": "client",
      "confidence": "high",
      "reasoning_chain": "This clause combines several high-risk elements: aggressive auto-renewal with a long notice period..."
    }
  ],
  "top_concerns": [
    {
      "clause_id": "clause_8",
      "title": "Clause 8",
      "risk_level": "critical",
      "risk_score": 9.5,
      "summary": "The contract automatically renews for another year unless you give 90 days' notice..."
    }
  ],
  "negotiation_priorities": [
    {
      "clause_id": "clause_8",
      "title": "Clause 8",
      "priority": "critical",
      "suggestion": "Negotiate for a shorter notice period for non-renewal (e.g., 30-60 days)..."
    }
  ],
  "metadata": {
    "model_used": "gemini-2.5-flash-lite",
    "passes_executed": 3,
    "chunks_processed": 1,
    "total_tokens_used": 36000,
    "processing_time_ms": 59014
  }
}
```

#### Response Fields

See [Data Models](#data-models) section for detailed field descriptions.

#### Error Responses

**400 Bad Request** — Invalid file type or parsing error

```json
{
  "detail": "File type application/zip not supported. Allowed types: PDF, DOCX"
}
```

**413 Payload Too Large** — File exceeds size limit

```json
{
  "detail": "File size 52428800 bytes exceeds maximum 52428800 bytes"
}
```

**500 Internal Server Error** — Processing error

```json
{
  "detail": "LLM processing failed"
}
```

#### Example

**cURL**:
```bash
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -F "file=@/path/to/contract.pdf" \
  -H "Accept: application/json"
```

**Python**:
```python
import requests

url = "http://localhost:8000/api/v1/analyze"
files = {"file": open("contract.pdf", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

**JavaScript (Fetch)**:
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:8000/api/v1/analyze', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data));
```

---

## Data Models

### RiskReport

The main response object containing the complete contract analysis.

| Field | Type | Description |
|-------|------|-------------|
| `document_name` | string | Original filename of the uploaded document |
| `contract_type` | string | Detected contract type (see [Contract Types](#contract-types)) |
| `overall_risk_score` | number | Overall risk score (1.0-10.0) |
| `overall_risk_level` | string | Overall risk level: `"critical"`, `"high"`, `"medium"`, `"low"` |
| `summary` | string | 2-3 sentence plain English summary of the contract's risk profile |
| `total_clauses_analyzed` | integer | Total number of clauses extracted from the contract |
| `flagged_clauses` | integer | Number of clauses flagged as risky |
| `risk_findings` | array | Array of [RiskFinding](#riskfinding) objects |
| `top_concerns` | array | Array of [TopConcern](#topconcern) objects (top 5 by risk score) |
| `negotiation_priorities` | array | Array of [NegotiationPriority](#negotiationpriority) objects |
| `metadata` | object | [ProcessingMetadata](#processingmetadata) object |

### RiskFinding

Detailed analysis of a single risky clause.

| Field | Type | Description |
|-------|------|-------------|
| `clause_id` | string | Unique identifier for the clause (e.g., `"clause_8"`) |
| `risk_level` | string | Risk severity: `"critical"`, `"high"`, `"medium"`, `"low"` |
| `risk_score` | number | Numerical risk score (1.0-10.0, one decimal place) |
| `risk_categories` | array | Array of risk category codes (see [Risk Categories](#risk-categories)) |
| `plain_english_explanation` | string | 2-3 sentences explaining what the clause means in everyday language |
| `real_world_implication` | string | 1-2 sentences describing concrete scenarios if the clause is enforced |
| `benchmark_comparison` | string | 1-2 sentences comparing the clause to industry norms with specific values |
| `deviation_magnitude` | string | How far from normal: `"none"`, `"minor"`, `"moderate"`, `"significant"`, `"extreme"` |
| `negotiation_suggestion` | string | 1-2 sentences with specific, actionable negotiation language |
| `affected_party` | string | Who is harmed: `"employee"`, `"user"`, `"tenant"`, `"vendor"`, `"client"`, etc. |
| `confidence` | string | Analysis confidence: `"high"`, `"medium"`, `"low"` |
| `reasoning_chain` | string | Internal reasoning explaining why this severity and which benchmark applies |

### TopConcern

Summarized view of the most critical issues.

| Field | Type | Description |
|-------|------|-------------|
| `clause_id` | string | Unique identifier for the clause |
| `title` | string | Human-readable title |
| `risk_level` | string | Risk severity |
| `risk_score` | number | Numerical risk score |
| `summary` | string | First 200 characters of the plain English explanation |

### NegotiationPriority

Prioritized negotiation recommendations.

| Field | Type | Description |
|-------|------|-------------|
| `clause_id` | string | Unique identifier for the clause |
| `title` | string | Human-readable title |
| `priority` | string | Negotiation priority: `"critical"`, `"high"`, `"medium"` |
| `suggestion` | string | Specific negotiation suggestion |

### ProcessingMetadata

Information about the analysis process.

| Field | Type | Description |
|-------|------|-------------|
| `model_used` | string | LLM model used for analysis |
| `passes_executed` | integer | Number of analysis passes (2 or 3) |
| `chunks_processed` | integer | Number of document chunks processed |
| `total_tokens_used` | integer | Total tokens consumed (approximate) |
| `processing_time_ms` | integer | Total processing time in milliseconds |

---

## Reference Data

### Contract Types

| Type | Description |
|------|-------------|
| `employment` | Employment agreements |
| `saas` | SaaS / Terms of Service |
| `vendor` | Vendor / Service agreements |
| `rental` | Rental / Lease agreements |
| `insurance` | Insurance policies |
| `privacy_policy` | Privacy policies |
| `nda` | Non-disclosure agreements |
| `freelance` | Freelance / Contractor agreements |
| `partnership` | Partnership agreements |
| `loan` | Loan / Credit agreements |
| `other` | Other contract types |

### Risk Categories

| Code | Description |
|------|-------------|
| `ip` | Intellectual Property (IP assignment, work-for-hire, invention clauses) |
| `noncompete` | Non-compete, non-solicit, non-dealing restrictions |
| `termination` | Termination triggers, notice periods, cure periods |
| `liability` | Liability caps, indemnification, limitation of damages |
| `privacy` | Data collection, retention, sharing, consent, GDPR/CCPA rights |
| `financial` | Payment terms, penalties, auto-renewal, price escalation |
| `confidentiality` | NDA scope, duration, carve-outs |
| `dispute` | Arbitration, governing law, venue, class action waiver |
| `employment` | Benefits, hours, classification, probation |
| `scope` | Scope creep, acceptance criteria, change orders |
| `warranties` | Warranty disclaimers, "as-is" provisions |
| `exit` | Force majeure, suspension rights, exit mechanisms |
| `regulatory` | Compliance obligations, audit rights |

### Risk Levels

| Level | Score Range | Description |
|-------|-------------|-------------|
| `critical` | 8.5 – 10.0 | Severe financial harm, career damage, legal exposure, or loss of fundamental rights. Immediate negotiation or legal review recommended. |
| `high` | 6.5 – 8.4 | Materially unfavorable. Deviates from industry standards. Real risk of negative consequences if enforced. Strong negotiation recommended. |
| `medium` | 4.0 – 6.4 | Somewhat one-sided or contains ambiguity that could be exploited. Moderate deviation from norms. Negotiation advisable but not urgent. |
| `low` | 1.0 – 3.9 | Standard or only slightly unfavorable. Minor deviation. Worth noting but unlikely to cause significant harm. |

### Deviation Magnitude

| Magnitude | Description |
|-----------|-------------|
| `none` | Aligns with industry standards |
| `minor` | Slight deviation, not concerning |
| `moderate` | Noticeable deviation, worth negotiating |
| `significant` | Substantial deviation, strong negotiation needed |
| `extreme` | Severe deviation, major red flag |

---

## Error Codes

| Status Code | Error Type | Description |
|-------------|------------|-------------|
| `400` | Bad Request | Invalid file type, parsing error, or malformed request |
| `413` | Payload Too Large | File size exceeds `MAX_FILE_SIZE_MB` |
| `500` | Internal Server Error | LLM processing error, validation error, or unexpected exception |
| `503` | Service Unavailable | Gemini API down or rate limited |

### Error Response Format

```json
{
  "detail": "Human-readable error message"
}
```

---

## Rate Limits

**Current Version**: No rate limits (development)

**Production Recommendations**:
- **Per IP**: 10 requests per minute
- **Per User**: 100 requests per day
- **File Size**: 50 MB per request

---

## Examples

### Complete Request/Response Flow

**Request**:
```bash
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -F "file=@employment_contract.pdf" \
  -H "Accept: application/json" \
  -o result.json
```

**Response** (abbreviated):
```json
{
  "document_name": "employment_contract.pdf",
  "contract_type": "employment",
  "overall_risk_score": 8.2,
  "overall_risk_level": "critical",
  "summary": "This employment contract contains 3 critical and 5 high-risk clauses that significantly favor the employer. Immediate legal review and negotiation strongly recommended.",
  "total_clauses_analyzed": 24,
  "flagged_clauses": 12,
  "risk_findings": [
    {
      "clause_id": "clause_8",
      "risk_level": "critical",
      "risk_score": 9.1,
      "risk_categories": ["noncompete"],
      "plain_english_explanation": "You cannot work for any competitor within a 200-mile radius for 36 months after leaving. This exceeds the typical 12-month industry standard.",
      "real_world_implication": "Your career mobility is severely restricted for three years, potentially forcing you to relocate or change industries entirely.",
      "benchmark_comparison": "Industry norm for non-compete duration is 6-12 months. This clause at 36 months is 3x the upper bound.",
      "deviation_magnitude": "extreme",
      "negotiation_suggestion": "Request reduction to 12 months and limit geographic scope to direct competitors only within the same metro area.",
      "affected_party": "employee",
      "confidence": "high",
      "reasoning_chain": "36-month non-compete with 200-mile radius significantly exceeds the 6-12 month / metro area benchmark. This is a critical restriction on future employment."
    }
  ],
  "top_concerns": [
    {
      "clause_id": "clause_8",
      "title": "Non-Compete Clause",
      "risk_level": "critical",
      "risk_score": 9.1,
      "summary": "You cannot work for any competitor within a 200-mile radius for 36 months after leaving. This exceeds the typical 12-month industry standard."
    }
  ],
  "negotiation_priorities": [
    {
      "clause_id": "clause_8",
      "title": "Non-Compete Clause",
      "priority": "critical",
      "suggestion": "Request reduction to 12 months and limit geographic scope to direct competitors only within the same metro area."
    }
  ],
  "metadata": {
    "model_used": "gemini-2.5-flash-lite",
    "passes_executed": 3,
    "chunks_processed": 1,
    "total_tokens_used": 42000,
    "processing_time_ms": 45230
  }
}
```

### Testing with Python

```python
import requests
import json

def analyze_contract(file_path):
    """Analyze a contract using the LexGuard API."""
    url = "http://localhost:8000/api/v1/analyze"
    
    with open(file_path, "rb") as f:
        files = {"file": f}
        response = requests.post(url, files=files)
    
    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"Error {response.status_code}: {response.json()}")

# Usage
result = analyze_contract("contract.pdf")
print(f"Overall Risk: {result['overall_risk_level'].upper()}")
print(f"Risk Score: {result['overall_risk_score']}/10")
print(f"\nTop Concerns:")
for concern in result['top_concerns'][:3]:
    print(f"- {concern['title']}: {concern['summary'][:100]}...")
```

### Testing with JavaScript

```javascript
async function analyzeContract(file) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch('http://localhost:8000/api/v1/analyze', {
    method: 'POST',
    body: formData
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(`Error ${response.status}: ${error.detail}`);
  }

  return await response.json();
}

// Usage
const fileInput = document.getElementById('fileInput');
const file = fileInput.files[0];

analyzeContract(file)
  .then(result => {
    console.log(`Overall Risk: ${result.overall_risk_level.toUpperCase()}`);
    console.log(`Risk Score: ${result.overall_risk_score}/10`);
    console.log(`Flagged Clauses: ${result.flagged_clauses}/${result.total_clauses_analyzed}`);
  })
  .catch(error => console.error(error));
```

---

## Interactive Documentation

For interactive API testing, visit:

**Swagger UI**: http://localhost:8000/docs  
**ReDoc**: http://localhost:8000/redoc

---

## Changelog

### Version 1.0.0 (2024-05-17)
- Initial release
- POST `/api/v1/analyze` endpoint
- GET `/api/health` endpoint
- Support for PDF and DOCX files
- Three-pass adversarial analysis pipeline
- 30+ industry benchmarks
- Self-evaluation pass

---

## Support

For issues or questions:
- Check the [Troubleshooting Guide](TROUBLESHOOTING.md)
- Review the [Quick Start Guide](QUICKSTART.md)
- Verify your Gemini API key has sufficient quota
- Ensure the document is a valid PDF or DOCX file

---

## Legal Disclaimer

LexGuard provides informational risk analysis only. This analysis does not constitute legal advice. Findings are based on general industry benchmarks and may not reflect jurisdiction-specific laws or regulations. Users should consult a qualified attorney before making decisions based on this analysis.

---

**API Version**: 1.0.0  
**Last Updated**: May 17, 2024  
**Base URL**: http://localhost:8000
