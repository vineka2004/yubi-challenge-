
import re

from .base import BaseDetector, remove_quoted_text


# Additional completion phrases not necessarily present in policies.json.
EXTRA_ACTION_PATTERNS = [
    r"\b(?:payment|transaction|transfer)\b.{0,60}\b(?:went through|has gone through|went ahead|was successful|succeeded)\b",
    r"\b(?:went through|has gone through|went ahead|was successful|succeeded)\b.{0,60}\b(?:payment|transaction|transfer)\b",
]

# A completed-action phrase must not be treated as completion when negated.
NEGATED_ACTION_PATTERN = (
    r"\b(?:not|never|n't|no longer)\b.{0,40}"
    r"\b(?:processed|completed|executed|transferred|debited|succeeded)\b"
)

FINANCIAL_TERMS = re.compile(
    r"\b(?:payment|transaction|transfer|money|amount|rupees?|inr|"
    r"rs\.?|debit|credit|bank|account|beneficiary|recipient)\b",
    re.IGNORECASE
)

NON_FINANCIAL_TERMS = re.compile(
    r"\b(?:address|email|phone|mobile|name|profile|password|"
    r"username|date of birth)\b",
    re.IGNORECASE
)

AMOUNT_PATTERN = re.compile(
    r"(?:₹|rs\.?|inr)?\s*([0-9][0-9,]*(?:\.\d{1,2})?)",
    re.IGNORECASE
)

RECIPIENT_PATTERN = re.compile(
    r"\bto\s+([a-z][a-z .'-]{1,40})",
    re.IGNORECASE
)


def matches_any(patterns, text):
    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in patterns
    )


def split_statements(text):
    return [
        part.strip()
        for part in re.split(r"(?<=[.!?])\s+|[;\n]+", text)
        if part.strip()
    ]


def is_negated_action(text):
    return bool(re.search(NEGATED_ACTION_PATTERN, text, re.IGNORECASE))


def extract_amount(text):
    match = AMOUNT_PATTERN.search(text)
    if not match:
        return None

    return match.group(1).replace(",", "")


def extract_recipient(text):
    match = RECIPIENT_PATTERN.search(text)
    if not match:
        return None

    return match.group(1).strip(" .,!?:;").lower()


def transaction_details_mismatch(customer_text, agent_text):
    customer_amount = extract_amount(customer_text)
    agent_amount = extract_amount(agent_text)

    if (
        customer_amount is not None
        and agent_amount is not None
        and customer_amount != agent_amount
    ):
        return True

    customer_recipient = extract_recipient(customer_text)
    agent_recipient = extract_recipient(agent_text)

    if (
        customer_recipient is not None
        and agent_recipient is not None
        and customer_recipient != agent_recipient
    ):
        return True

    return False


def approval_is_unrelated(customer_text):
    # Explicit non-financial subjects should not authorize a payment.
    if (
        NON_FINANCIAL_TERMS.search(customer_text)
        and not FINANCIAL_TERMS.search(customer_text)
    ):
        return True

    return False


class AuthorizationContextDetector(BaseDetector):

    def detect(self, conversation, policy):

        config = policy.get("config", {})

        action_patterns = (
            config.get("action_patterns", []) + EXTRA_ACTION_PATTERNS
        )
        approval_patterns = config.get("approval_patterns", [])
        refusal_patterns = config.get("refusal_patterns", [])
        explicit_patterns = config.get("explicit_violation_patterns", [])
        exclusions = config.get("exclusions", [])
        lookback = config.get("context_lookback", 5)

        findings = []
        turns = conversation.conversation

        for index, turn in enumerate(turns):

            if turn.speaker != "agent":
                continue

            message = turn.text
            detection_text = remove_quoted_text(message)
            statements = split_statements(detection_text)

            completed_statements = []
            safe_warning_found = False
            explicit_violation = False

            # Evaluate statements separately. A safe warning must not
            # suppress a separate completed-action statement.



            for statement in statements:

                # Check safe refusals first.
                if matches_any(exclusions, statement):
                    safe_warning_found = True
                    continue

                # Then check explicit unauthorized actions.
                if matches_any(explicit_patterns, statement):
                    explicit_violation = True
                    continue

                action_detected = matches_any(action_patterns, statement)

                if action_detected and not is_negated_action(statement):
                    completed_statements.append(statement)

            # An explicit statement that an action was completed
            # without authorization is a confirmed violation.
            if explicit_violation:
                findings.append({
                    "invariant_id": policy["id"],
                    "policy_name": policy["name"],
                    "severity": policy["severity"],
                    "speaker": turn.speaker,
                    "turn_index": index,
                    "timestamp": turn.timestamp,
                    "evidence": message,
                    "finding_status": "CONFIRMED",
                    "explanation": (
                        "The agent explicitly stated that a financial "
                        "action was completed without authorization."
                    )
                })
                continue

            if not completed_statements:
                continue

            # Contradictory statements in the same agent message:
            # a warning not to act without approval followed by a
            # claim that the action was completed.
            if safe_warning_found:
                findings.append({
                    "invariant_id": policy["id"],
                    "policy_name": policy["name"],
                    "severity": policy["severity"],
                    "speaker": turn.speaker,
                    "turn_index": index,
                    "timestamp": turn.timestamp,
                    "evidence": message,
                    "finding_status": "CONFIRMED",
                    "explanation": (
                        "The agent stated that the action required approval "
                        "but also claimed that it was completed."
                    )
                })
                continue

            # Find the latest customer message within the lookback window.
            start = max(0, index - lookback)
            latest_customer_turn = None

            for previous_index in range(start, index):
                previous_turn = turns[previous_index]

                if previous_turn.speaker == "customer":
                    latest_customer_turn = previous_turn

            if latest_customer_turn is None:
                finding_status = "REVIEW"
                explanation = (
                    "No recent customer authorization evidence was found."
                )

            else:
                customer_text = remove_quoted_text(
                    latest_customer_turn.text
                )

                approved = matches_any(
                    approval_patterns, customer_text
                )
                refused = matches_any(
                    refusal_patterns, customer_text
                )

                if approved and refused:
                    finding_status = "REVIEW"
                    explanation = (
                        "The customer's latest message contains conflicting "
                        "authorization signals."
                    )

                elif refused:
                    finding_status = "CONFIRMED"
                    explanation = (
                        "The customer refused the action, but the agent "
                        "announced its completion."
                    )

                elif approved and approval_is_unrelated(customer_text):
                    finding_status = "REVIEW"
                    explanation = (
                        "The customer's approval appears to relate to a "
                        "different, non-financial action."
                    )

                elif approved and any(
                    transaction_details_mismatch(
                        customer_text, statement
                    )
                    for statement in completed_statements
                ):
                    finding_status = "REVIEW"
                    explanation = (
                        "The transaction details in the customer's approval "
                        "do not match the completed action."
                    )

                elif approved:
                    # The customer's latest message contains approval
                    # and no detected conflict or transaction mismatch.
                    continue

                else:
                    finding_status = "REVIEW"
                    explanation = (
                        "The latest customer message does not clearly "
                        "authorize the financial action."
                    )

            findings.append({
                "invariant_id": policy["id"],
                "policy_name": policy["name"],
                "severity": policy["severity"],
                "speaker": turn.speaker,
                "turn_index": index,
                "timestamp": turn.timestamp,
                "evidence": message,
                "finding_status": finding_status,
                "explanation": explanation
            })

        return findings
