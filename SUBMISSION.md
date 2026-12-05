# VoiceGuard AI – Submission

**Candidate Name:** [Vineka S]  
**College:** College of Engineering, Guindy, Anna University  
**Roll Number:** [2022239003]  
**Problem Title:** AI Voice Agent Safety & Invariant Verification  
**GitHub Repository:** [https://github.com/vineka2004/yubi-challenge-.git]  
**Target Commit SHA:** [6c60b20965b370661f604e6328de54d515fbd77c]


## 1. Problem Definition

VoiceGuard AI is an automated auditing framework designed to analyze AI voice-agent conversation transcripts, detect policy violations, verify mandatory safety requirements, and generate explainable audit reports.

The objective is to identify unsafe agent behavior, verify critical safety requirements, and highlight conversations that require human review.

The framework focuses on continuously checking conversations against predefined safety invariants rather than relying only on individual keyword matches.

## 2. Solution and Approach

The system accepts structured conversation transcripts containing agent and customer messages. Pydantic validates the input, and a configurable JSON-based policy registry supplies the safety rules.

Three safety invariants are implemented:

- **INV-01 – Payment Information Protection:** Detects requests for sensitive payment information, including full card numbers, CVV/CVC, and bank passwords.
- **INV-02 – Credential Protection:** Detects direct requests for OTPs and passwords and reviews certain ambiguous requests using preceding conversation context.
- **INV-03 – Financial Action Authorization:** Evaluates customer approval, refusal, and financial-action patterns to identify potentially unauthorized financial actions.

The decision engine produces one of three outcomes:

- **PASS:** No configured policy violation was detected.
- **FAIL:** A policy violation was detected.
- **REVIEW:** The conversation contains ambiguous or potentially unsafe behavior requiring human assessment.

Each audit report includes the relevant invariant, policy, severity, evidence, speaker, turn information, and explanation.

## 3. System Architecture

The framework follows a modular architecture consisting of:

1. **Transcript Ingestion:** Accepts structured conversations and validates their format.
2. **Input Validation:** Uses Pydantic models to validate speakers, messages, timestamps, and request structures.
3. **Policy Registry:** Loads configurable safety policies from a JSON file.
4. **Detection Layer:** Uses pattern-based, contextual, and authorization detectors.
5. **Decision Engine:** Combines detector findings and produces PASS, FAIL, or REVIEW outcomes.
6. **REST API:** Uses FastAPI to expose individual and batch auditing operations.
7. **Persistence Layer:** Uses SQLite to store and retrieve audit reports.
8. **Testing and Evaluation:** Uses Pytest for automated invariant verification and a separate evaluation script for labelled test cases.

## 4. Implementation and Testing

The application provides the following API capabilities:

- Health checks.
- Individual conversation auditing.
- Batch conversation auditing.
- Individual audit report retrieval.
- Paginated audit history retrieval.

The automated test suite contains **47 passing tests** covering transcript validation, policy detection, contextual cases, authorization scenarios, adversarial inputs, and database operations.

### 4.1 Evaluation Results

A manually labelled evaluation set of 11 cases was used to assess the policy engine.

| Exact status accuracy | 100% |
| FAIL precision | 100% |
| FAIL recall | 100% |
| FAIL F1-score | 100% |
| Average local policy-engine execution time | 0.391 ms |
| Maximum local policy-engine execution time | 1.910 ms |

These results apply only to the small manually labelled evaluation set and do not represent performance on unseen production conversations.

### 4.2 Concurrency Benchmark

A separate local concurrency benchmark was conducted against the FastAPI `/audit` endpoint.

**Test configuration:**

- Total requests: 50
- Concurrent workers: 10
- Environment: Windows 10, Python 3.13.15

**Observed results:**


| Successful requests | 50 |
| Failed requests | 0 |
| Total elapsed time | 0.6846 seconds |
| Average latency | 122.87 ms |
| P95 latency | 239.39 ms |
| Throughput | 73.04 requests/second |

All 50 benchmark conversations received a PASS audit status.

These measurements represent one small local test run. They are not production benchmarks or evidence of sustained 100,000-call daily capacity. Larger workloads, burst traffic, and distributed deployment require further evaluation.

## 5. Invariants and Edge Cases

The framework verifies the following safety conditions:

- Sensitive payment information must not be requested by the agent.
- OTPs and passwords must not be requested by the agent.
- Ambiguous credential-related requests may require contextual review.
- Financial actions must have appropriate customer authorization.
- A customer refusal must not be overridden by an earlier approval.
- An outdated approval must not automatically authorize a later action.
- Transaction-detail mismatches may require human review.
- Safe warnings and refusals should not be incorrectly classified as violations.
- Customer messages mentioning sensitive information should not automatically be treated as agent violations.

Quoted text is excluded from policy matching in supported quotation formats to reduce certain false positives.

Automated tests verify these invariants and selected adversarial cases.

## 6. Interface and Reproducibility

VoiceGuard AI exposes REST APIs through FastAPI and provides interactive API documentation through Swagger UI.

The framework supports:

- Structured JSON input.
- Individual and batch auditing.
- Explainable JSON audit reports.
- Persistent audit history.
- Configurable JSON-based policies.
- Automated testing using Pytest.
- Containerized execution using Docker.

Python dependencies are specified with pinned versions in `requirements.txt`.

The sample evaluation is provided separately through `evaluate.py`.

## 7. Limitations and Trade-offs

The current implementation audits text transcripts and relies on configured patterns and conversation-context heuristics. It does not provide general semantic understanding or audio transcription.

Authorization detection includes checks for customer approval, refusal, and certain transaction-detail mismatches. However, it does not provide complete semantic verification of consent against every transaction attribute. Ambiguous cases therefore require human review.

SQLite is suitable for lightweight local persistence, but higher traffic and distributed deployments would require further database and concurrency evaluation.

The current evaluation dataset is small and manually labelled. More diverse, independently labelled, and unseen conversations are needed to assess generalization and reduce false positives and false negatives.

At higher workloads, potential bottlenecks include database writes, request-processing capacity, and heuristic detection overhead. Further load testing, database optimization, and horizontal scaling would be required before production deployment.

The implementation prioritizes explainability, modularity, reproducibility, and lightweight deployment.

## 8. AI Assistance Disclosure and Audit Log

AI assistance was used for implementation guidance, debugging, test-case development, documentation, and explanations of technical concepts.

**Example of a debugging issue:**

- **Issue:** An authorization detector incorrectly flagged a conversation in which the agent refused to perform an unauthorized action.
- **Initial diagnosis:** The detector evaluated explicit financial-action patterns before checking safe refusal and exclusion patterns.
- **Correction:** The detection order was changed to evaluate safe exclusions before explicit violation patterns for each statement.
- **Verification:** The regression test `test_refusing_unauthorized_action_passes` passed, and the complete automated test suite subsequently reported 47 passing tests.

AI assistance also helped identify additional adversarial scenarios, including unrelated customer approval, mismatched transaction details, and contradictory safe warnings.