# LexGuard Backend — Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Set Up Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your Gemini API key
# GEMINI_API_KEY=your_actual_api_key_here
```

**Get a Gemini API key**: https://aistudio.google.com/app/apikey

### Step 2: Run the Server

**Option A: Using the run script (recommended)**
```bash
./run.sh
```

**Option B: Manual setup**
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the server
python -m app.main
```

The server will start on http://localhost:8000

### Step 3: Test the API

**Option A: Using the test script**
```bash
python test_api.py path/to/your/contract.pdf
```

**Option B: Using curl**
```bash
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -F "file=@path/to/your/contract.pdf"
```

**Option C: Using the interactive docs**

Open http://localhost:8000/docs in your browser and use the Swagger UI.

---

## 📋 What You'll Get

The API returns a comprehensive risk report:

```json
{
  "document_name": "employment_contract.pdf",
  "contract_type": "employment",
  "overall_risk_score": 7.2,
  "overall_risk_level": "high",
  "summary": "Plain English summary of the contract's risk profile",
  "total_clauses_analyzed": 22,
  "flagged_clauses": 8,
  "risk_findings": [
    {
      "clause_id": "clause_14",
      "risk_level": "critical",
      "risk_score": 9.1,
      "plain_english_explanation": "What this means in everyday language",
      "real_world_implication": "What could happen if enforced",
      "benchmark_comparison": "How this compares to industry norms",
      "negotiation_suggestion": "Specific language to propose"
    }
  ],
  "top_concerns": [...],
  "negotiation_priorities": [...]
}
```

---

## 🔧 Configuration Options

Edit `.env` to customize:

```bash
# LLM Configuration
GEMINI_MODEL=gemini-2.0-flash-exp  # or gemini-2.0-pro-exp for higher quality
GEMINI_TIMEOUT=120                  # seconds

# File Upload Limits
MAX_FILE_SIZE_MB=50
ALLOWED_FILE_TYPES=application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document

# Processing Options
ENABLE_PASS3=True                   # Enable self-evaluation pass
PASS3_MIN_FLAGGED_CLAUSES=3         # Minimum flagged clauses to trigger Pass 3

# Logging
DEBUG=True                          # Enable debug mode
LOG_LEVEL=INFO                      # DEBUG, INFO, WARNING, ERROR
```

---

## 📚 API Endpoints

### Health Check
```bash
GET /api/health
```

### Analyze Contract
```bash
POST /api/v1/analyze
Content-Type: multipart/form-data
Body: file (PDF or DOCX)
```

### Interactive Documentation
```
http://localhost:8000/docs
```

---

## 🐛 Troubleshooting

### "Module not found" errors
```bash
# Make sure you're in the virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### "API key not configured" error
```bash
# Check your .env file
cat .env | grep GEMINI_API_KEY

# Make sure it's not the placeholder value
```

### "File too large" error
```bash
# Increase the limit in .env
MAX_FILE_SIZE_MB=100
```

### OCR not working (for scanned PDFs)
```bash
# Install Tesseract OCR
# macOS:
brew install tesseract

# Ubuntu/Debian:
sudo apt-get install tesseract-ocr

# Also install poppler for pdf2image
# macOS:
brew install poppler

# Ubuntu/Debian:
sudo apt-get install poppler-utils
```

---

## 📖 Next Steps

1. **Read the full README.md** for architecture details
2. **Check ARCHITECTURE.md** in the Docs folder for system design
3. **Review LexGuard-SKILL.md** to understand the adversarial reasoning framework
4. **Explore the code** starting from `app/main.py`

---

## 💡 Tips

- Start with small contracts (< 20 pages) to test
- Use `DEBUG=True` in `.env` for detailed logs
- Check `/api/health` to verify the server is running
- Use the Swagger UI at `/docs` for interactive testing
- The first request may be slow as the model initializes

---

## 🎯 Example Use Cases

1. **Employment Contracts**: Identify non-compete overreach, IP assignment issues
2. **SaaS Terms**: Find data ownership problems, liability limitations
3. **Rental Agreements**: Spot unfair termination clauses, excessive deposits
4. **NDAs**: Check for overly broad confidentiality scope
5. **Freelance Contracts**: Detect payment issues, scope creep risks

---

## 📞 Support

For issues or questions:
- Check the logs in the terminal where the server is running
- Review the error response from the API
- Ensure your Gemini API key has sufficient quota
- Verify the document is a valid PDF or DOCX file

Happy analyzing! 🎉
