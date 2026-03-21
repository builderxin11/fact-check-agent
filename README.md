# Fact Check Agent

**AI-powered Chrome Extension that verifies text with one click.**

Highlight any text on a webpage — AI extracts claims, searches the web for evidence, and tells you what's true, false, or unverified. Built with LangGraph, AWS Bedrock, and Tavily Search.

---

## How It Works

```
┌─────────────────────────────────────────────────────────────────┐
│  Chrome Extension                                               │
│                                                                 │
│  1. Highlight text  →  2. Click "Verify"  →  3. See results    │
│     on any page          floating button       in Side Panel    │
└──────────────────────────────┬──────────────────────────────────┘
                               │ POST /api/v1/verify
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  Backend (FastAPI + LangGraph)                                  │
│                                                                 │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────────┐  │
│  │   Extract     │    │   Search     │    │   Verify         │  │
│  │   Claims      │───▶│   Evidence   │───▶│   Each Claim     │  │
│  │  (Bedrock)    │    │  (Tavily)    │    │  (Bedrock)       │  │
│  └──────────────┘    └──────────────┘    └──────────────────┘  │
│         │                                        │              │
│         │            Fan-out: parallel            │              │
│         └────────── per claim ───────────────────┘              │
└─────────────────────────────────────────────────────────────────┘
```

## Features

- **One-click verification** — Highlight text, click Verify, get results
- **Sentence & document level** — Works on single claims or multi-paragraph text
- **Three verdicts** — Each claim is rated **Supported**, **Refuted**, or **Unverified**
- **Source citations** — Every verdict links to the web sources used
- **Parallel processing** — Multiple claims verified concurrently via LangGraph fan-out
- **Configurable models** — Swap Bedrock models via environment variables, no code changes
- **Serverless deployment** — Runs on AWS Lambda + API Gateway

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Extension | Chrome Manifest V3, Vanilla JS, Side Panel API |
| Backend | Python, FastAPI, LangGraph |
| LLM | AWS Bedrock (Claude Haiku for extraction, Sonnet for verification) |
| Search | Tavily Search API |
| Infra | AWS Lambda, API Gateway (SAM) |
| Package Manager | uv |

## Quick Start

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (`pip install uv`)
- Chrome browser
- AWS account with [Bedrock model access](https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html) enabled
- [Tavily API key](https://tavily.com/) (free tier available)

### 1. Clone & install

```bash
git clone https://github.com/builderxin11/fact-check-agent.git
cd fact-check-agent/backend
uv sync
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `backend/.env`:
```env
FACTCHECK_TAVILY_API_KEY=tvly-your-key-here
FACTCHECK_AWS_REGION=us-east-1
FACTCHECK_BEDROCK_CLAIM_EXTRACTION_MODEL=us.anthropic.claude-3-5-haiku-20241022-v1:0
FACTCHECK_BEDROCK_VERIFICATION_MODEL=us.anthropic.claude-sonnet-4-20250514-v1:0
```

Ensure AWS credentials are configured (`aws configure` or environment variables).

### 3. Start the backend

```bash
cd backend
uv run uvicorn src.fact_checker.main:app --reload --port 8000
```

Verify it's running:
```bash
curl http://localhost:8000/api/v1/health
# {"status":"ok","version":"0.1.0"}
```

### 4. Load the Chrome Extension

1. Open `chrome://extensions`
2. Enable **Developer mode** (top right toggle)
3. Click **Load unpacked** → select the `extension/` directory
4. The Fact Checker icon appears in your toolbar

### 5. Use it

1. Go to any webpage
2. Highlight a piece of text (at least 10 characters)
3. Click the floating **Verify** button
4. The Side Panel opens with verification results

## API

### `POST /api/v1/verify`

```bash
curl -X POST http://localhost:8000/api/v1/verify \
  -H "Content-Type: application/json" \
  -d '{
    "text": "The Eiffel Tower is 330 meters tall and was completed in 1889.",
    "source_url": "https://example.com"
  }'
```

**Response:**
```json
{
  "id": "uuid",
  "original_text": "The Eiffel Tower is 330 meters tall...",
  "claims": [
    {
      "claim": "The Eiffel Tower is 330 meters tall.",
      "status": "Supported",
      "confidence": 0.95,
      "reasoning": "Multiple sources confirm the height is 330 meters.",
      "sources": [
        {"title": "Wikipedia", "url": "https://...", "snippet": "..."}
      ]
    }
  ],
  "summary": {"total_claims": 2, "supported": 2, "refuted": 0, "unverified": 0},
  "processing_time_ms": 3200
}
```

### `GET /api/v1/health`

Returns `{"status": "ok", "version": "0.1.0"}`.

## Deploy to AWS

Requires [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html).

```bash
cd backend/infra
sam build
sam deploy --guided
```

SAM will prompt for your Tavily API key and Bedrock model configuration. After deployment, update `extension/shared/constants.js` with the API Gateway URL from the output.

## Project Structure

```
fact-check-agent/
├── extension/                      # Chrome Extension (Manifest V3)
│   ├── manifest.json
│   ├── content/                    # Text selection + floating Verify button
│   ├── background/                 # Service worker: API calls, side panel
│   ├── sidepanel/                  # Results UI: claims, verdicts, sources
│   └── shared/                     # Constants, API wrapper
│
├── backend/                        # Python Backend
│   ├── pyproject.toml              # Dependencies (uv)
│   ├── src/fact_checker/
│   │   ├── main.py                 # FastAPI app
│   │   ├── config.py               # Settings via env vars
│   │   ├── models.py               # Pydantic request/response schemas
│   │   ├── routes/verify.py        # API endpoints
│   │   ├── agent/                  # LangGraph pipeline
│   │   │   ├── graph.py            # StateGraph definition
│   │   │   ├── state.py            # TypedDict state
│   │   │   ├── nodes.py            # extract / search / verify nodes
│   │   │   └── prompts.py          # LLM prompt templates
│   │   ├── services/               # External service wrappers
│   │   │   ├── llm.py              # ChatBedrock factory
│   │   │   └── search.py           # Tavily client
│   │   └── lambda_handler.py       # Mangum adapter for AWS Lambda
│   ├── infra/                      # SAM deployment templates
│   └── tests/                      # 16 tests (pytest)
```

## Testing

```bash
cd backend
uv run pytest -v
```

```
tests/test_claim_extractor.py   3 passed   # Claim extraction + JSON parsing
tests/test_lambda_handler.py    3 passed   # Lambda via Mangum + API Gateway events
tests/test_search.py            2 passed   # Tavily search + error handling
tests/test_verifier.py          2 passed   # Cross-verification + fallback
tests/test_verify_endpoint.py   6 passed   # FastAPI endpoints + validation
```

## Configuration

All settings are configurable via environment variables (prefix `FACTCHECK_`):

| Variable | Default | Description |
|----------|---------|-------------|
| `FACTCHECK_AWS_REGION` | `us-east-1` | AWS region for Bedrock |
| `FACTCHECK_BEDROCK_CLAIM_EXTRACTION_MODEL` | `us.anthropic.claude-3-5-haiku-20241022-v1:0` | Fast model for claim extraction |
| `FACTCHECK_BEDROCK_VERIFICATION_MODEL` | `us.anthropic.claude-sonnet-4-20250514-v1:0` | Reasoning model for verification |
| `FACTCHECK_TAVILY_API_KEY` | — | Tavily Search API key (required) |
| `FACTCHECK_CORS_ALLOWED_ORIGINS` | `["*"]` | Allowed CORS origins |
| `FACTCHECK_MAX_CLAIMS_PER_REQUEST` | `10` | Max claims to extract per request |
| `FACTCHECK_MAX_TEXT_LENGTH` | `5000` | Max input text length |

## License

MIT
