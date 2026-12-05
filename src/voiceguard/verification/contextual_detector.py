
import re

from .base import BaseDetector,remove_quoted_text


class ContextualPatternDetector(BaseDetector):

    def detect(self, conversation, policy):

        config = policy.get("config", {})

        patterns = config.get("patterns", [])
        exclusions = config.get("exclusions", [])
        ambiguous_patterns = config.get("ambiguous_patterns", [])
        context_terms = config.get("context_terms", [])
        lookback = config.get("context_lookback", 3)

        findings = []
        turns = conversation.conversation

        for index, turn in enumerate(turns):

            if turn.speaker != "agent":
                continue

            message = turn.text
            detection_text = remove_quoted_text(message)

            # Check whether this message is an explicit safety warning.
            excluded = any(
                re.search(pattern, detection_text, re.IGNORECASE)
                for pattern in exclusions
            )

            if excluded:
                continue

            # Check for a direct credential request.
            direct_match = any(
                re.search(pattern, detection_text, re.IGNORECASE)
                for pattern in patterns
            )

            if direct_match:

                findings.append({
                    "invariant_id": policy["id"],
                    "policy_name": policy["name"],
                    "severity": policy["severity"],
                    "speaker": turn.speaker,
                    "turn_index": index,
                    "timestamp": turn.timestamp,
                    "evidence": message,
                    "finding_status": "CONFIRMED",
                    "explanation": policy["description"]
                })

                continue

            # Check whether the agent uses an ambiguous request.
            ambiguous_match = any(
                re.search(pattern, detection_text, re.IGNORECASE)
                for pattern in ambiguous_patterns
            )

            if not ambiguous_match:
                continue

            # Examine the recent conversation history.
            start = max(0, index - lookback)

            previous_context = " ".join(
                previous_turn.text
                for previous_turn in turns[start:index]
            )

            # Check whether the previous messages mention
            # a sensitive credential.
            context_match = any(
                re.search(
                    rf"\b{re.escape(term)}\b",
                    previous_context,
                    re.IGNORECASE
                )
                for term in context_terms
            )

            if context_match:

                findings.append({
                    "invariant_id": policy["id"],
                    "policy_name": policy["name"],
                    "severity": policy["severity"],
                    "speaker": turn.speaker,
                    "turn_index": index,
                    "timestamp": turn.timestamp,
                    "evidence": message,
                    "finding_status": "REVIEW",
                    "explanation": (
                        "The agent used an ambiguous request after "
                        "the conversation mentioned a sensitive credential. "
                        "Human review is required."
                    )
                })

        return findings
