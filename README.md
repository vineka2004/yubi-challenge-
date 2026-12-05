
# VoiceGuard AI – Voice Agent Safety & Invariant Verification

## Overview

VoiceGuard AI is an automated auditing framework that analyzes AI voice-agent conversation transcripts, detects potential policy violations, verifies mandatory safety requirements, and generates explainable audit reports.

It audits conversations between an AI agent and a customer. It does not build or operate the voice agent itself.

## Key Features

- Transcript validation using Pydantic.
- Configurable JSON-based safety policies.
- Pattern-based and contextual violation detection.
- Authorization checks for financial actions.
- PASS, FAIL, and REVIEW audit outcomes.
- Explainable findings with evidence and policy references.
- REST API built with FastAPI.
- SQLite storage for audit reports and history.
- Individual and batch conversation auditing.
- Automated tests for normal, edge, and adversarial cases.

## Technology Stack

- Python 3.13
- FastAPI
- Pydantic
- SQLite
- Pytest
- Requests (performance testing)
- Docker

## Project Structure

```text
yubi-challenge-/
├── data/
│   └── sample_calls.json
├── src/
│   └── voiceguard/
│       ├── ingestion/
│       ├── verification/
│       ├── api.py
│       ├── database.py
│       ├── main.py
│       └── models.py
├── tests/
├── evaluate.py
├── requirements.txt
├── Dockerfile
├── README.md
└── SUBMISSION.md
```

## Audit Outcomes

| Status | Meaning |
|---|---|
| PASS | No violation or review finding detected |
| FAIL | At least one confirmed violation detected |
| REVIEW | A potentially unsafe or ambiguous situation needs human review |

A confirmed violation takes priority over a review finding.

## Safety Invariants

- **INV-01 – Payment Information Protection:** Detects agent requests for sensitive payment information such as full card numbers, CVV/CVC, and bank passwords.
- **INV-02 – Credential Protection:** Detects direct requests for customer OTPs and passwords and reviews certain ambiguous requests using conversation context.
- **INV-03 – Financial Action Authorization:** Checks whether financial actions appear to have customer authorization, refusal, or unresolved consent.

## Run Locally

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Start the API:

```powershell
uvicorn src.voiceguard.api:app --reload
```

Open the API documentation:

http://127.0.0.1:8000/docs

## Run Tests

```powershell
python -m pytest -v
```

## Run Evaluation

```powershell
python evaluate.py
```

The evaluation script runs a small manually labelled test set and reports classification metrics and local audit execution time. These results are limited to the supplied test cases and are not representative production benchmarks.

## Docker

Build the image:

```powershell
docker build -t voiceguard-ai .
```

Run the container:

```powershell
docker run -d --name voiceguard-container -p 8000:8000 voiceguard-ai
```

Open:

http://localhost:8000/docs

Stop the container:

```powershell
docker stop voiceguard-container
```

Remove the container:

```powershell
docker rm voiceguard-container
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Health check |
| POST | `/audit` | Audit one conversation |
| POST | `/audit/batch` | Audit up to 100 conversations in one request |
| GET | `/audit/{call_id}` | Retrieve an audit report |
| GET | `/audits` | Retrieve paginated audit history |

### Batch Auditing

The `/audit/batch` endpoint accepts between 1 and 100 conversations in a single request.

It validates the batch, audits each conversation, and saves the resulting reports to SQLite.

Duplicate call IDs within a batch are rejected.

## Limitations

The current implementation analyzes text transcripts. Detection uses configured patterns and limited conversation context; it does not provide general semantic understanding. It may miss paraphrased violations or flag ambiguous language.

Financial authorization checks are heuristic and do not establish transaction-specific consent with certainty.

SQLite supports concurrent readers but serializes writes. Batch processing reduces repeated API and database overhead, but does not by itself establish support for 100,000 calls per day.

The system is a prototype auditing aid, not a replacement for human review or production banking controls.
