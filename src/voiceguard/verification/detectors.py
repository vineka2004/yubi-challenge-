
import re

from src.voiceguard.verification.base import BaseDetector,remove_quoted_text


class PatternDetector(BaseDetector):
    """
    Configurable pattern-based detector.

    Patterns are supplied through the policy configuration,
    rather than being embedded in the audit engine.
    """

    def detect(self, conversation, policy):

        config = policy.get("config", {})

        patterns = config.get("patterns", [])
        exclusions = config.get("exclusions", [])

        findings = []

        for index, turn in enumerate(conversation.conversation):

            # Only audit agent messages for this policy.
            if turn.speaker != "agent":
                continue

            message = turn.text
            detection_text = remove_quoted_text(message)

            # Ignore messages matching configured exclusions.
            excluded = any(
                re.search(pattern, detection_text, re.IGNORECASE)
                for pattern in exclusions
            )

            if excluded:
                continue

            # Find a matching violation pattern.
            matched = any(
                re.search(pattern, detection_text, re.IGNORECASE)
                for pattern in patterns
            )

            if matched:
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

        return findings
