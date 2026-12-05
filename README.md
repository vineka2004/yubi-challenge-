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
- Evidence and explanations for detected findings.
- REST API built with FastAPI.
- SQLite storage for audit reports and history.
- Automated tests for normal and adversarial cases.

## Technology Stack

- Python 3.13
- FastAPI
- Pydantic
- SQLite
- Pytest
- Docker

## Project Structure

```text
voiceguard/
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

Create and activate a virtual environment, then install dependencies:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Start the API:

```powershell
uvicorn src.voiceguard.api:app --reload
```

Open the API documentation:

http://127.0.0.1:8000/docs

## Run Tests

```powershell
pytest -q
```

## Run Evaluation

```powershell
python evaluate.py
```

The evaluation script runs a small, manually labelled test set and reports classification metrics and local audit execution time.

## Run with Docker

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
| POST | `/audit` | Audit a conversation |
| GET | `/audit/{call_id}` | Retrieve an audit report |
| GET | `/audits` | Retrieve paginated audit history |

## Limitations

The current implementation analyzes text transcripts. Detection uses configured patterns and limited conversation context; it does not provide general semantic understanding. It may miss paraphrased violations or flag ambiguous language. Financial authorization checks are heuristic and do not establish transaction-specific consent with certainty.

The system is a prototype auditing aid, not a replacement for human review or production banking controls.