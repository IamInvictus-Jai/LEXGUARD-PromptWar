# LEXGUARD — AI Rights & Contract Intelligence System

## Architecture Document

---

## 1. Problem Statement

Individuals and organizations routinely accept legally binding agreements — employment contracts, vendor agreements, subscription terms, rental agreements, insurance policies, platform ToS, and privacy policies — without fully understanding their implications. These documents contain complex legal language with restrictive clauses, hidden liabilities, broad IP transfers, automatic renewals, one-sided arbitration mechanisms, unfavorable termination conditions, and excessive data collection practices.

LexGuard is an AI-powered contract intelligence platform that analyzes legal and quasi-legal documents to identify potentially harmful, exploitative, ambiguous, or high-risk clauses before users agree to them. It extracts and classifies clauses, evaluates contractual risks, reasons about real-world implications, and provides interpretable explanations from the perspective of the affected party.

---

## 2. Proposed Solution — Multi-Pass Adversarial Reasoning Pipeline

LexGuard uses a **4-layer multi-pass architecture** where each layer has a distinct responsibility. The system treats the LLM not as a summarizer but as an adversarial legal analyst — reading every contract purely from the perspective of the person who would be harmed by it.

### The 4 Layers

```
Layer 1 — SKILL.md (System Prompt Engineering Layer)
    Injected as system prompt into every LLM call.
    Contains: adversarial reasoning framework, industry benchmarks,
    risk taxonomy, output schema contract, negotiation heuristics.

Layer 2 — Benchmark Corpus (Grounded Knowledge Layer)
    ~30-40 curated legal benchmarks embedded inside SKILL.md.
    Covers: non-compete norms, notice periods, IP assignment
    standards, data retention rules, arbitration benchmarks.
    Sourced from SHRM, GDPR, AAA, CCPA, Bar association guidelines.

Layer 3 — Two-Pass Extraction + Risk Reasoning Pipeline
    Pass 1: Full contract → clause extraction with dependency tagging
    Pass 2: Batched clause bundles → risk reasoning per clause

Layer 4 — Self-Evaluation Pass
    Pass 3: LLM reviews its own output against the original
    contract. Catches missed clauses, normalizes severity ratings,
    improves plain-English explanations, guards against hallucination.
```

---

## 3. Backend Architecture — Python FastAPI

### 3.1 Technology Stack

| Component           | Technology                              |
|----------------------|-----------------------------------------|
| Framework            | FastAPI (async)                         |
| LLM Provider         | Google Gemini 2.5 Flash/Pro             |
| PDF Parsing          | PyMuPDF (fitz)                          |
| DOCX Parsing         | python-docx                             |
| OCR (scanned docs)   | pytesseract + pdf2image                 |
| Server               | Uvicorn                                 |
| Validation           | Pydantic v2                             |

### 3.2 Directory Structure

```
backend/
├── main.py                    # FastAPI app, CORS, routes
├── config.py                  # Model config, thresholds, API keys
├── requirements.txt
│
├── routers/
│   └── analyze.py             # POST /analyze endpoint
│
├── services/
│   ├── document_parser.py     # PDF, DOCX, scanned doc → plain text
│   ├── chunker.py             # Smart boundary-aware chunking
│   ├── pipeline.py            # Orchestrates Pass 1 → 2 → 3
│   ├── pass1_extraction.py    # Clause extraction + dependency tagging
│   ├── pass2_reasoning.py     # Batched risk reasoning per clause
│   ├── pass3_evaluation.py    # Self-evaluation + refinement
│   └── llm_client.py          # Gemini API wrapper (async)
│
├── prompts/
│   ├── SKILL.md               # Master system prompt (Layer 1 + 2)
│   ├── pass1_prompt.py        # Pass 1 extraction prompt template
│   ├── pass2_prompt.py        # Pass 2 reasoning prompt template
│   └── pass3_prompt.py        # Pass 3 self-evaluation prompt template
│
├── models/
│   ├── clause.py              # Clause, Dependency, RiskFinding schemas
│   └── report.py              # Final risk report schema
│
└── utils/
    ├── text_utils.py          # Cleaning, normalization
    └── cache.py               # Document hash → result caching
```

### 3.3 Request Flow

```
Client POST /analyze
  │  (multipart: file upload)
  ▼
┌──────────────────────────────────────────────────────────┐
│  Document Parser                                         │
│  ┌─────────┐  ┌──────────┐  ┌──────────────────────┐    │
│  │  PDF    │  │  DOCX    │  │  Scanned (OCR)       │    │
│  │ PyMuPDF │  │ python-  │  │ pdf2image +          │    │
│  │         │  │ docx     │  │ pytesseract           │    │
│  └────┬────┘  └────┬─────┘  └──────────┬───────────┘    │
│       └─────────────┴──────────────────┘                 │
│                     │                                    │
│              raw plain text                              │
└─────────────────────┬────────────────────────────────────┘
                      ▼
┌──────────────────────────────────────────────────────────┐
│  Smart Chunker                                           │
│                                                          │
│  if len(text) <= CHAR_THRESHOLD:                         │
│      chunks = [text]          # single chunk, no split   │
│  else:                                                   │
│      chunks = split_at_clause_boundaries(text)           │
│                                                          │
│  CHAR_THRESHOLD = model_context_window × 0.6             │
│  Gemini 2.5 Flash: 1M tokens → ~600K chars threshold     │
│  Gemini 2.5 Pro:   1M tokens → ~600K chars threshold     │
└─────────────────────┬────────────────────────────────────┘
                      ▼
┌──────────────────────────────────────────────────────────┐
│  PASS 1 — Clause Extraction                              │
│  (per chunk, with definitions carry-forward)             │
│                                                          │
│  Input:  SKILL.md (system) + definitions_ledger + chunk  │
│  Output: Structured JSON per clause:                     │
│                                                          │
│  {                                                       │
│    "contract_type": "employment | saas | vendor | ...",   │
│    "clauses": [                                          │
│      {                                                   │
│        "id": "clause_14",                                │
│        "title": "Termination",                           │
│        "raw_text": "...",                                │
│        "category": "termination | ip | privacy | ...",   │
│        "defined_terms_used": ["Material Breach"],        │
│        "references_clause_ids": ["clause_2"],            │
│        "initial_risk_signal": "high | medium | low"      │
│      }                                                   │
│    ],                                                    │
│    "definitions_ledger": {                               │
│      "Material Breach": "as defined in clause 2: ..."    │
│    }                                                     │
│  }                                                       │
│                                                          │
│  For multi-chunk contracts:                              │
│  ┌────────┐    ┌────────┐    ┌────────┐                  │
│  │Chunk 1 │───▶│Chunk 2 │───▶│Chunk 3 │                  │
│  └────────┘    └────────┘    └────────┘                  │
│  ledger={}     ledger from    ledger from                │
│                chunk 1        chunk 1+2                   │
│                                                          │
│  After all chunks: merge + deduplicate clause list        │
└─────────────────────┬────────────────────────────────────┘
                      ▼
┌──────────────────────────────────────────────────────────┐
│  PASS 2 — Batched Risk Reasoning                         │
│                                                          │
│  Input per clause bundle:                                │
│  - clause raw_text (~200 tokens)                         │
│  - referenced dependency clauses (~400 tokens)           │
│  - relevant benchmark from SKILL.md (~500 tokens)        │
│                                                          │
│  All bundles batched into ONE API call:                   │
│  {                                                       │
│    "clause_bundles": [bundle_1, bundle_2, ...],          │
│    "instruction": "Analyze each independently"           │
│  }                                                       │
│                                                          │
│  Output per clause:                                      │
│  {                                                       │
│    "clause_id": "clause_14",                             │
│    "risk_level": "critical | high | medium | low",       │
│    "risk_score": 8.5,                                    │
│    "risk_categories": ["financial", "employment"],       │
│    "plain_english_explanation": "...",                    │
│    "real_world_implication": "...",                       │
│    "benchmark_comparison": "Exceeds 12-month norm...",   │
│    "negotiation_suggestion": "...",                      │
│    "affected_party": "employee | user | vendor"          │
│  }                                                       │
│                                                          │
│  Raw contract text is NOT sent here.                     │
│  Only compact clause bundles. Cost-efficient.            │
└─────────────────────┬────────────────────────────────────┘
                      ▼
┌──────────────────────────────────────────────────────────┐
│  PASS 3 — Self-Evaluation + Refinement (Layer 4)         │
│                                                          │
│  Input:                                                  │
│  - Pass 2 risk findings JSON (~4K tokens)                │
│  - Original clause list from Pass 1 (~2K tokens)         │
│  - NO raw contract text (already retired)                │
│                                                          │
│  Evaluation criteria:                                    │
│  1. Coverage — did any risky clauses get missed?          │
│  2. Consistency — are severity ratings calibrated?        │
│  3. Clarity — are explanations actually understandable?   │
│  4. Hallucination guard — do claims trace to clause text? │
│  5. Completeness — are negotiation suggestions present?   │
│                                                          │
│  Output: refined risk JSON + confidence score per clause  │
│                                                          │
│  Early exit optimization:                                │
│  if flagged_clauses < 3 → skip Pass 3 (low-risk doc)     │
└─────────────────────┬────────────────────────────────────┘
                      ▼
┌──────────────────────────────────────────────────────────┐
│  Final Risk Report Assembly                              │
│                                                          │
│  {                                                       │
│    "document_name": "...",                               │
│    "contract_type": "employment",                        │
│    "overall_risk_score": 7.2,                            │
│    "overall_risk_level": "high",                         │
│    "summary": "plain English 2-3 sentence summary",      │
│    "total_clauses_analyzed": 22,                         │
│    "flagged_clauses": 8,                                 │
│    "risk_findings": [ ... ],                             │
│    "top_concerns": [ ... ],                              │
│    "negotiation_priorities": [ ... ],                    │
│    "metadata": {                                         │
│      "model_used": "gemini-2.5-flash",                   │
│      "passes_executed": 3,                               │
│      "chunks_processed": 1,                              │
│      "total_tokens_used": 36000,                         │
│      "processing_time_ms": 8400                          │
│    }                                                     │
│  }                                                       │
└──────────────────────────────────────────────────────────┘
```

### 3.4 Smart Chunking — Boundary-Aware Strategy

The chunking module handles contracts that exceed the safe context threshold. It never splits mid-clause.

```
THRESHOLD CALCULATION
─────────────────────────────────────────────
model_context_window × 0.6 = safe char limit
Reserve 40% for: system prompt + output tokens

Gemini 2.5 Flash/Pro (1M tokens) → ~600K chars
In practice: most contracts (< 100 pages) never chunk.
```

**Chunking algorithm:**

```python
def smart_chunk(contract_text: str, threshold: int) -> list[str]:
    if len(contract_text) <= threshold:
        return [contract_text]

    # Detect clause boundaries using regex patterns:
    # "Section X", "Clause X", "Article X", "X.", "X)"
    # Also: numbered headings, ALL-CAPS headings, horizontal rules
    boundaries = find_clause_boundaries(contract_text)

    chunks = []
    current_chunk = ""
    for segment in split_at(contract_text, boundaries):
        if len(current_chunk) + len(segment) > threshold:
            chunks.append(current_chunk)
            current_chunk = segment
        else:
            current_chunk += segment
    if current_chunk:
        chunks.append(current_chunk)

    return chunks
```

**Definitions carry-forward across chunks:**

```
Chunk 1 processed → extracts definitions ledger:
  {"Material Breach": "...", "Confidential Information": "..."}

Chunk 2 processed → receives [ledger + chunk 2 text]
  → appends new definitions to ledger

Chunk 3 processed → receives [updated ledger + chunk 3 text]

After all chunks: merge all clause lists, deduplicate by ID.
```

This ensures cross-chunk term references are never lost. The LLM processing Chunk 2 always has Chunk 1's definitions available.

### 3.5 Token Flow & Cost Optimization

```
OPTIMIZED TOKEN FLOW
─────────────────────────────────────────────────────
Pass 1:  SKILL.md + full contract text
         ~22,000 tokens → outputs clause JSON (~3K)
         Raw contract text is RETIRED after this pass.

Pass 2:  Batched clause bundles + benchmark context
         ~8,000 tokens → outputs risk JSON (~4K)
         NOT the full contract. Only compact bundles.

Pass 3:  Risk JSON + clause list (no raw contract)
         ~6,000 tokens → refined risk JSON
─────────────────────────────────────────────────────
Total:   ~36,000 tokens per analysis
         (vs ~63,000 for naive full-context-every-pass)
         43% cost reduction.
```

**Additional optimizations:**

| Strategy           | Description                                                              |
|--------------------|--------------------------------------------------------------------------|
| Model tiering      | Use Flash for Pass 1 (mechanical extraction), Pro for Pass 2 + 3 (reasoning) |
| Early exit         | If Pass 1 flags < 3 risky clauses, skip Pass 3 entirely                  |
| Document caching   | Hash uploaded document, cache result. Same file = instant response       |
| Streaming          | Stream Pass 2 output to frontend as it arrives for perceived speed       |

### 3.6 API Endpoints

```
POST /api/analyze
    Body: multipart/form-data (file: PDF | DOCX)
    Response: Full risk report JSON
    Status codes: 200, 400 (unsupported format), 413 (file too large), 500

GET /api/health
    Response: { "status": "ok", "model": "gemini-2.5-flash" }
```

---

## 4. Frontend Architecture — React + Tailwind

### 4.1 Technology Stack

| Component       | Technology                   |
|-----------------|------------------------------|
| Framework        | React 18 (Vite)             |
| Styling          | Tailwind CSS                |
| Icons            | Lucide React                |
| Charts           | Recharts                    |
| File Upload      | react-dropzone              |
| HTTP Client      | fetch (native)              |
| State            | React useState/useReducer   |

### 4.2 Directory Structure

```
frontend/
├── index.html
├── vite.config.js
├── tailwind.config.js
├── package.json
│
├── src/
│   ├── main.jsx
│   ├── App.jsx                 # Root: routing between views
│   │
│   ├── views/
│   │   ├── UploadView.jsx      # File upload + drag-and-drop
│   │   ├── AnalyzingView.jsx   # Loading state with pass indicators
│   │   └── ResultsView.jsx     # Full risk report display
│   │
│   ├── components/
│   │   ├── FileDropzone.jsx    # Drag-and-drop upload area
│   │   ├── PassIndicator.jsx   # Shows which pass is running
│   │   ├── RiskSummaryCard.jsx # Overall score + risk level
│   │   ├── RiskGauge.jsx       # Visual gauge for overall score
│   │   ├── ClauseCard.jsx      # Individual clause risk card
│   │   ├── RiskBadge.jsx       # Critical/High/Medium/Low badge
│   │   ├── NegotiationTip.jsx  # Negotiation suggestion display
│   │   └── ReportMetadata.jsx  # Tokens used, time, model info
│   │
│   └── utils/
│       └── api.js              # POST /analyze, handle response
│
└── public/
    └── favicon.svg
```

### 4.3 UI Flow

```
┌─────────────────────────────────────────────────────────┐
│                    UPLOAD VIEW                           │
│                                                         │
│  ┌───────────────────────────────────────────────────┐  │
│  │                                                   │  │
│  │         ┌─────────────────────────┐               │  │
│  │         │   Drop your contract    │               │  │
│  │         │   here or click to      │               │  │
│  │         │   browse                │               │  │
│  │         │                         │               │  │
│  │         │   PDF, DOCX supported   │               │  │
│  │         └─────────────────────────┘               │  │
│  │                                                   │  │
│  │              [ Analyze Contract ]                  │  │
│  └───────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│                  ANALYZING VIEW                          │
│                                                         │
│   Pass 1: Extracting clauses...        ██████████░ 80%  │
│   Pass 2: Analyzing risks...           ░░░░░░░░░░  --   │
│   Pass 3: Self-evaluation...           ░░░░░░░░░░  --   │
│                                                         │
│   "Reading your contract as an adversarial analyst..."   │
└─────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│                   RESULTS VIEW                           │
│                                                         │
│  ┌─────────────────────────────────────────────┐        │
│  │  Overall Risk: HIGH (7.2/10)   ████████░░   │        │
│  │  Contract Type: Employment Agreement         │        │
│  │  22 clauses analyzed · 8 flagged             │        │
│  │  "This contract contains several aggressive  │        │
│  │   clauses that significantly favor the        │        │
│  │   employer..."                                │        │
│  └─────────────────────────────────────────────┘        │
│                                                         │
│  ┌─ CRITICAL ──────────────────────────────────┐        │
│  │  Non-Compete Clause (Section 8)              │        │
│  │  Risk Score: 9.1                             │        │
│  │                                              │        │
│  │  What this means:                            │        │
│  │  "You cannot work for any competitor within  │        │
│  │   a 200-mile radius for 36 months after      │        │
│  │   leaving. This exceeds the typical 12-month │        │
│  │   industry standard."                        │        │
│  │                                              │        │
│  │  Negotiation tip:                            │        │
│  │  "Request reduction to 12 months and limit   │        │
│  │   geographic scope to direct competitors."   │        │
│  └──────────────────────────────────────────────┘       │
│                                                         │
│  ┌─ HIGH ──────────────────────────────────────┐        │
│  │  IP Assignment (Section 12)                  │        │
│  │  Risk Score: 7.8                             │        │
│  │  ...                                         │        │
│  └──────────────────────────────────────────────┘       │
│                                                         │
│  ┌─ MEDIUM ────────────────────────────────────┐        │
│  │  ...                                         │        │
│  └──────────────────────────────────────────────┘       │
│                                                         │
│  ┌─ Metadata ──────────────────────────────────┐        │
│  │  Model: gemini-2.5-flash · 3 passes          │        │
│  │  36,000 tokens · 8.4s processing time        │        │
│  └──────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────┘
```

### 4.4 Component Behavior

**RiskSummaryCard** — displays the overall risk gauge (0-10 scale), contract type detected, total clauses vs flagged count, and a 2-3 sentence plain-English summary.

**ClauseCard** — each flagged clause rendered as an expandable card. Color-coded border by severity (red = critical, orange = high, yellow = medium, blue = low). Shows clause title, section reference, risk score, plain-English explanation, benchmark comparison, and negotiation suggestion. Cards sorted by risk score descending.

**PassIndicator** — three-step progress bar showing which LLM pass is currently running. Provides perceived responsiveness even before results arrive.

---

## 5. Why Not RAG?

RAG (Retrieval-Augmented Generation) was evaluated and intentionally rejected for this use case.

**The fundamental mismatch:** RAG's strength is searching a large external corpus that cannot fit in context. A contract is 5-50 pages — it fits entirely within Gemini 2.5's 1M token context window. RAG adds retrieval error for no retrieval benefit.

**Specific problems RAG introduces for contracts:**

1. **Chunking destroys cross-clause dependencies.** "Material Breach" defined in Clause 2 is enforced in Clause 14. Naive RAG chunks them separately. The embedding for Clause 14 is semantically distant from Clause 2. Retrieval misses the dependency. The LLM hallucinates or gives incomplete analysis.

2. **Embeddings find semantic similarity, not legal dependency.** Two clauses about "termination" are semantically similar but may have opposite implications (employer-triggered vs employee-triggered). Embedding similarity ≠ legal relevance.

3. **The knowledge base is small enough to inject directly.** The industry benchmarks needed for comparative analysis (non-compete norms, notice periods, data retention standards) total ~30-40 reference points — roughly 2K tokens. This fits trivially in the system prompt. No retrieval pipeline needed.

4. **Infrastructure overhead.** RAG requires a vector database, embedding model, chunking pipeline, retrieval logic, and reranking. All of this adds latency, cost, failure modes, and implementation time with zero benefit for documents that fit in context.

**What we use instead:** Full-context injection (entire contract in Pass 1) combined with curated benchmarks baked into the system prompt. This gives 100% retrieval accuracy (everything is in context) with zero retrieval latency.

---

## 6. Why Not LLM Wiki?

LLM Wiki (using an LLM agent to read/write a structured file-based knowledge store) was the initial approach considered and abandoned.

**The core incompatibility:** LLM Wiki was designed for an agentic loop — an AI IDE reads files, writes files, navigates directories using tools. This is fundamentally incompatible with a stateless LLM API call, which is what runs in production.

**Specific failures:**

1. **Ingestion requires file I/O tools.** The LLM Wiki agent needs to read the uploaded contract, parse it, and write structured files to disk. A stateless API call (Gemini API) has no file system access.

2. **Query requires search tools.** Retrieving from the wiki requires the agent to search and read files. Again, unavailable in a stateless API call without building a full custom tool chain.

3. **Complexity for no benefit.** Building the custom tool chain to make LLM Wiki work in production is equivalent to building a RAG pipeline — the exact thing we're trying to avoid.

**What we use instead:** The two-pass pipeline achieves the same semantic linking that LLM Wiki promised (cross-clause dependency resolution) without any file I/O at runtime. Pass 1 extracts the full dependency graph. Pass 2 receives pre-resolved clause bundles. The dependency resolver is 30 lines of Python dict lookups, not an agent loop.

---

## 7. Advantages of This Architecture

### 7.1 Prompt Engineering Depth

This architecture demonstrates multi-layered prompt engineering: a curated SKILL.md with adversarial reasoning patterns, structured output contracts, industry benchmarks, and a risk taxonomy. Three distinct prompt roles across three passes — extractor, analyst, reviewer. This is the core differentiator at a PromptWar event.

### 7.2 Zero Context Loss

Full-context injection in Pass 1 means no clause is analyzed in isolation. Cross-clause dependencies (definitions, overrides, exemptions) are visible to the LLM in their entirety. The definitions carry-forward ledger extends this guarantee even for documents that exceed the safe threshold and require chunking.

### 7.3 Contract-Agnostic

No predefined clause templates. No hardcoded contract types. The LLM discovers what's risky dynamically based on the document's content. Works on employment contracts, SaaS terms, vendor agreements, rental contracts, insurance policies, privacy policies — anything.

### 7.4 Self-Correcting

Layer 4 (Pass 3) implements LLM-as-Judge: the system reviews its own output for missed clauses, inconsistent severity ratings, unclear explanations, and ungrounded claims. This is a recognized pattern in production LLM systems for improving reliability.

### 7.5 Cost-Efficient

The raw contract text is sent to the LLM exactly once (Pass 1). All subsequent passes operate on compact structured JSON. This cuts token usage by ~43% compared to sending the full contract in every pass.

### 7.6 Stateless & Deployable

No vector database. No agent loops. No file I/O at runtime. The entire pipeline is three sequential (or partially parallel) API calls. Deployable as a single FastAPI service with no infrastructure dependencies beyond the Gemini API.

---

## 8. Scalability & Future Scope

### 8.1 Immediate Scalability

| Dimension      | Current (Hackathon)               | Production-Ready                         |
|----------------|-----------------------------------|------------------------------------------|
| Concurrency    | Single request, sequential        | Async pipeline, multiple concurrent users |
| Caching        | In-memory dict (document hash)    | Redis/Memcached with TTL                 |
| Model tiering  | Single model all passes           | Flash for Pass 1, Pro for Pass 2+3       |
| File size      | Up to ~100 pages                  | Smart chunking handles any size          |
| Streaming      | Wait for full result              | SSE streaming Pass 2 results as they arrive |

### 8.2 Future Scope

**Multi-document comparison** — upload two versions of a contract (original vs revised) and diff the risk profiles. Highlight what changed, what improved, what got worse.

**Jurisdiction-aware analysis** — integrate jurisdiction-specific statute databases. A non-compete clause legal in Texas may be unenforceable in California. This is where RAG becomes justified: a large, structured legal corpus that varies by jurisdiction.

**Historical risk profiling** — store anonymized analysis results to build a dataset of risk patterns across contract types. Enable aggregate insights: "85% of SaaS contracts we've analyzed have one-sided arbitration clauses."

**Collaborative review** — multiple stakeholders annotate and discuss flagged clauses in real-time. Add comments, mark clauses as accepted/negotiated/rejected.

**Browser extension** — analyze Terms of Service directly on websites before the user clicks "I Agree."

**API-first platform** — expose the analysis pipeline as an API for integration into contract management systems, HR platforms, and legal tech tools.

**Fine-tuned models** — fine-tune a smaller model on the accumulated analysis data to reduce cost and latency while maintaining quality. The structured output schema from Pass 1 and Pass 2 serves as training data naturally.

**Multi-language support** — analyze contracts in languages other than English. The architecture is language-agnostic; only the SKILL.md benchmarks need localization.

---

## 9. System Flow — End to End

```
User uploads PDF/DOCX
        │
        ▼
  Document Parser ──────────────────── extracts plain text
        │
        ▼
  Length Check ─────────────────────── threshold decision
        │
   ┌────┴────┐
   │ ≤ limit │ > limit
   │         │
   ▼         ▼
 Single    Smart Chunker ──────────── clause-boundary splits
 chunk       │
   │    ┌────┴────────────────┐
   │    │ Chunk 1  Chunk 2 .. │
   │    │ (definitions carry- │
   │    │  forward between    │
   │    │  chunks)            │
   │    └─────────┬───────────┘
   └──────────────┤
                  ▼
  PASS 1: Clause Extraction ────────── SKILL.md as system prompt
        │                              Full text (or chunk + ledger)
        │                              → structured clause JSON
        ▼
  PASS 2: Batched Risk Reasoning ───── Clause bundles + benchmarks
        │                              → risk findings per clause
        │                              Raw contract text NOT sent
        ▼
  Flagged clause count check
        │
   ┌────┴────┐
   │ ≥ 3     │ < 3
   ▼         ▼
  PASS 3    Skip ──────────────────── early exit optimization
  Self-eval  │
   │         │
   ▼         │
  Refined    │
  output     │
   │         │
   └────┬────┘
        ▼
  Risk Report Assembly ────────────── final JSON response
        │
        ▼
  Frontend renders ────────────────── risk cards, gauge, tips
```

---

## 10. Presentation Talking Points

1. "We chose a multi-pass adversarial reasoning pipeline over RAG because contracts fit entirely in the LLM's context window — RAG adds retrieval error with zero retrieval benefit."

2. "Our system reads every contract from the perspective of the person who would be harmed by it. Not summarization — adversarial analysis."

3. "Pass 1 extracts clauses and their dependencies. Pass 2 reasons about risk using curated industry benchmarks. Pass 3 is a self-evaluation layer where the LLM critiques its own output for missed risks and inconsistent ratings."

4. "For contracts exceeding the context threshold, we use boundary-aware chunking with a definitions carry-forward ledger — so cross-clause references are never lost regardless of document size."

5. "The raw contract text is sent to the LLM exactly once. All subsequent passes operate on compact structured JSON — cutting token cost by 43%."

6. "This is not a ChatGPT wrapper. It's a 4-layer prompt architecture with structured output contracts, adversarial reasoning frameworks, curated benchmarks, and self-correction. That's what prompt engineering looks like in production."
