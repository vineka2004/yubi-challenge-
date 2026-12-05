# VoiceGuard AI – Submission

**Candidate Name:** [Vineka S]  
**College:** College of Engineering, Guindy, Anna University  
**Roll Number:** [2022239003]  
**Problem Title:** AI Voice Agent Safety & Invariant Verification  
**GitHub Repository:** [https://github.com/vineka2004/yubi-challenge-.git]  
**Target Commit SHA:** [eb01e91aba6c571150801c1f3425664de06562b4]

## 1. Problem Definition

VoiceGuard AI is an automated auditing framework that analyzes AI voice-agent conversation transcripts, detects policy violations, verifies mandatory safety requirements, and generates explainable audit reports.

The objective is to identify unsafe agent behavior and highlight conversations that require human review.

## 2. Approach

The system accepts structured conversation transcripts containing agent and customer messages. Pydantic validates the input, and a configurable JSON policy registry supplies the safety rules.

Three invariants are implemented:

- **INV-01 – Payment Information Protection:** Detects requests for sensitive payment information such as full card numbers, CVV/CVC, and bank passwords.
- **INV-02 – Credential Protection:** Detects direct requests for OTPs and passwords and reviews certain ambiguous requests using preceding conversation context.
- **INV-03 – Financial Action Authorization:** Uses customer approval, refusal, and financial-action patterns to identify potentially unauthorized actions.

The decision engine produces PASS, FAIL, or REVIEW results. Reports include evidence, severity, policy identification, and explanations.

## 3. Architecture

The project consists of:

1. Transcript ingestion and Pydantic validation.
2. JSON-based policy configuration.
3. Pluggable pattern, contextual, and authorization detectors.
4. Central decision engine.
5. FastAPI endpoints for auditing and retrieving reports.
6. SQLite database for audit history.
7. Pytest-based automated testing and a separate evaluation script.

## 4. Implementation and Testing

The application provides endpoints for health checks, conversation auditing, individual report retrieval, and paginated audit history.

The automated test suite contains **42 passing tests** covering transcript validation, policy detection, contextual cases, authorization scenarios, adversarial inputs, and database operations.

A manually labelled evaluation set of 11 cases achieved:

- Exact status accuracy: 100%
- FAIL precision: 100%
- FAIL recall: 100%
- FAIL F1-score: 100%
- Average local policy-engine execution time: 0.391 ms
- Maximum local policy-engine execution time: 1.910 ms

These measurements apply only to the small evaluation set and local policy-engine execution. They are not production performance guarantees or representative banking benchmarks.

## 5. Invariants and Edge Cases

The implementation considers customer versus agent messages, safe warnings, direct credential requests, ambiguous contextual requests, customer approval and refusal, missing authorization, and outdated approval followed by a newer customer message.

Quoted text is excluded from policy matching in supported quotation formats to reduce certain false positives.

## 6. Interface and Reproducibility

The project exposes REST APIs using FastAPI and provides interactive API documentation through Swagger UI.

It supports local execution using pinned Python dependencies and containerized execution using Docker.

## 7. Limitations and Trade-offs

The current implementation audits text transcripts and relies on configured patterns and limited conversation context. It does not provide general semantic understanding or audio transcription. Authorization detection is heuristic and does not reliably bind consent to specific transaction details. Human review remains necessary for ambiguous cases.

The implementation prioritizes explainability, modularity, reproducibility, and a lightweight local deployment.

## 8. AI Assistance Disclosure

AI assistance was used for implementation guidance, debugging, test-case development, documentation, and explanation of technical concepts. The project code, execution, testing, and final verification were performed by the candidate. All submitted claims and results should be independently verified by the candidate.