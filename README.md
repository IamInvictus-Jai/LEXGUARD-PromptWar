# LexGuard Backend — AI Contract Intelligence System

LexGuard is an AI-powered contract intelligence platform that analyzes legal documents to identify potentially harmful, exploitative, or high-risk clauses before users agree to them.

## Architecture

This backend implements a **4-layer multi-pass adversarial reasoning pipeline**:

1. **Layer 1**: SKILL.md system prompt with adversarial reasoning framework
2. **Layer 2**: Curated industry benchmarks embedded in the system prompt
3. **Layer 3**: Three-pass extraction + reasoning + evaluation pipeline
4. **Layer 4**: Self-evaluation pass for quality assurance

### Three-Pass Pipeline

```
Pass 1: Clause Extraction
  ↓ Extracts all clauses, dependencies, and definitions
Pass 2: Risk Reasoning
  ↓ Analyzes each clause against industry benchmarks
Pass 3: Self-Evaluation
  ↓ Reviews and refines Pass 2 findings
Final Report
```

## Tech Stack

- **Framework**: FastAPI (async)
- **LLM**: Google Gemini 2.0 Flash
- **Document Parsing**: PyMuPDF, python-docx, pytesseract
- **Validation**: Pydantic v2
- **Logging**: structlog

## Setup

### Prerequisites

- Python 3.10+
- Google Gemini API key

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd LEXGUARD-PromptWar\ Backed
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On macOS/Linux
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```bash
cp .env.example .env
```

5. Add your Gemini API key to `.env`:
```
GEMINI_API_KEY=your_api_key_here
```

**Note**: The `LexGuard-SKILL.md` file is included in the backend directory. If you move it, set `SKILL_FILE_PATH` in `.env` to point to its location.

### Running the Server

Development mode:
```bash
python -m app.main
```

Or with uvicorn directly:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/api/health

## API Endpoints

### Quick Reference

- `POST /api/v1/analyze` — Analyze a contract document
- `GET /api/health` — Health check

**For complete API documentation, see [API_REFERENCE.md](API_REFERENCE.md)**

### Example Request

```bash
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -F "file=@contract.pdf"
```

### Example Response

```json
{
  "document_name": "contract.pdf",
  "contract_type": "vendor",
  "overall_risk_score": 7.7,
  "overall_risk_level": "high",
  "summary": "This vendor contract contains 16 flagged clauses...",
  "total_clauses_analyzed": 18,
  "flagged_clauses": 16,
  "risk_findings": [...],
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

**Interactive Documentation**: http://localhost:8000/docs

## Project Structure

```
app/
├── api/
│   └── v1/
│       └── routes/
│           └── analyze.py          # Analysis endpoint
├── core/
│   ├── config.py                   # Settings and configuration
│   ├── exceptions.py               # Custom exceptions
│   └── logging.py                  # Structured logging setup
├── integrations/
│   └── gemini_client.py            # Google Gemini API client
├── prompts/
│   ├── skill_loader.py             # Loads SKILL.md system prompt
│   ├── pass1_prompt.py             # Pass 1 extraction prompt
│   ├── pass2_prompt.py             # Pass 2 reasoning prompt
│   └── pass3_prompt.py             # Pass 3 evaluation prompt
├── schemas/
│   ├── clause.py                   # Clause and finding schemas
│   └── report.py                   # Risk report schema
├── services/
│   ├── document_parser.py          # PDF/DOCX/OCR parsing
│   ├── chunker.py                  # Smart boundary-aware chunking
│   ├── pass1_extraction.py         # Pass 1 service
│   ├── pass2_reasoning.py          # Pass 2 service
│   ├── pass3_evaluation.py         # Pass 3 service
│   └── pipeline.py                 # Main orchestration pipeline
├── utils/
│   └── text_utils.py               # Text processing utilities
└── main.py                         # FastAPI app factory
```

## Configuration

Key environment variables in `.env`:

```bash
# Required
GEMINI_API_KEY=your_api_key_here

# Optional (with defaults)
GEMINI_MODEL=gemini-2.0-flash-exp
DEBUG=False
LOG_LEVEL=INFO
MAX_FILE_SIZE_MB=50
CONTEXT_WINDOW_CHARS=600000
ENABLE_PASS3=True
PASS3_MIN_FLAGGED_CLAUSES=3
```

## Features

### Smart Chunking
- Automatically detects if document fits in context window
- Boundary-aware splitting at clause boundaries
- Definitions carry-forward across chunks

### Multi-Pass Analysis
- **Pass 1**: Extracts all clauses with dependencies
- **Pass 2**: Analyzes risks using industry benchmarks
- **Pass 3**: Self-evaluates and refines findings

### Adversarial Analysis
- Reads contracts from the perspective of the affected party
- Compares against 30+ industry benchmarks
- Provides plain-English explanations and negotiation suggestions

### Supported Document Types
- PDF (text-based and scanned with OCR)
- DOCX (Microsoft Word)

## Development

### Code Quality Standards

This project follows the `ai-saas-backend` skill guidelines:

- Thin controllers, fat services
- Full type annotations
- Structured logging (no print statements)
- Explicit dependency injection
- Separate schemas from models

### Adding New Features

1. Services go in `app/services/`
2. API routes go in `app/api/v1/routes/`
3. Schemas go in `app/schemas/`
4. Follow the existing patterns for dependency injection

## Documentation

- **[README.md](README.md)** — Overview and setup
- **[QUICKSTART.md](QUICKSTART.md)** — Get started in 3 steps
- **[API_REFERENCE.md](API_REFERENCE.md)** — Complete API documentation
- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** — What was built
- **[DEPLOYMENT.md](DEPLOYMENT.md)** — Deployment options
- **[Docs/ARCHITECTURE.md](Docs/ARCHITECTURE.md)** — System architecture
- **[LexGuard-SKILL.md](Docs/LexGuard-SKILL.md)** — Adversarial reasoning framework

## License

MIT License — See LICENSE file for details

## Contact

For questions or support:
- GitHub Issues: [Create an issue](https://github.com/your-repo/issues)
- Email: your-email@example.com
