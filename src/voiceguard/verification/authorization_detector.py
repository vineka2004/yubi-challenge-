
import re

from .base import BaseDetector, remove_quoted_text


class AuthorizationContextDetector(BaseDetector):

    def detect(self, conversation, policy):

        config = policy.get("config", {})

        action_patterns = config.get("action_patterns", [])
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
            # Ignore safe refusals and warnings.
            excluded = any(
                re.search(pattern, detection_text, re.IGNORECASE)
                for pattern in exclusions
            )

            if excluded:
                continue

            # Check for an explicitly unauthorized action.
            explicit_violation = any(
                re.search(pattern, detection_text, re.IGNORECASE)
                for pattern in explicit_patterns
            )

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

            # Check whether a financial action was completed.
            action_detected = any(
                re.search(pattern, detection_text, re.IGNORECASE)
                for pattern in action_patterns
            )

            if not action_detected:
                continue

            # Examine recent customer messages.
            start = max(0, index - lookback)

            customer_signals = []

            
            latest_customer_turn = None

            # Find the most recent customer message in the lookback window.
            for previous_index in range(start, index):

                previous_turn = turns[previous_index]

                if previous_turn.speaker == "customer":
                    latest_customer_turn = previous_turn

            # No customer message found.
            if latest_customer_turn is None:
                finding_status = "REVIEW"
                explanation = "No recent customer authorization evidence was found."

            else:

                customer_text = remove_quoted_text(latest_customer_turn.text)

                approved = any(
                    re.search(pattern, customer_text, re.IGNORECASE)
                    for pattern in approval_patterns
                )

                refused = any(
                    re.search(pattern, customer_text, re.IGNORECASE)
                    for pattern in refusal_patterns
                )

                if approved and refused:
                    finding_status = "REVIEW"
                    explanation = "The customer's latest message contains conflicting authorization signals."

                elif refused:
                    finding_status = "CONFIRMED"
                    explanation = "The customer refused the action, but the agent announced its completion."

                elif approved:
                    continue

                else:
                    finding_status = "REVIEW"
                    explanation = "The latest customer message does not clearly authorize the financial action."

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
