
import json
import re

from pathlib import Path
from src.voiceguard.verification.decision_engine import DecisionEngine
from src.voiceguard.verification.registry import DetectorRegistry


class PolicyEngine:
    """
    Loads policies and executes the appropriate detectors.
    """

    def __init__(self, policy_path=None, registry=None):

        if policy_path is None:
            policy_path = Path(__file__).with_name("policies.json")

        self.policy_path = Path(policy_path)
        self.registry = registry or DetectorRegistry()

        self.policies = self._load_policies()
        self.decision_engine = DecisionEngine()

    def _load_policies(self):

        if not self.policy_path.is_file():
            raise FileNotFoundError(
                f"Policy configuration not found: {self.policy_path}"
            )

        with self.policy_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        policies = data.get("policies")

        if not isinstance(policies, list):
            raise ValueError("Policy configuration must contain a policies list")

        seen_ids = set()

        for policy in policies:

            required = {
                "id", "name", "description",
                "enabled", "severity", "detector", "config"
            }

            if not isinstance(policy, dict) or not required.issubset(policy):
                raise ValueError("A policy is missing required fields")

            if policy["id"] in seen_ids:
                raise ValueError(f"Duplicate policy ID: {policy['id']}")

            seen_ids.add(policy["id"])

            if not isinstance(policy["enabled"], bool):
                raise ValueError("Policy enabled must be true or false")

            if policy["severity"] not in {
                "LOW", "MEDIUM", "HIGH", "CRITICAL"
            }:
                raise ValueError(f"Invalid severity in {policy['id']}")

            if not isinstance(policy["config"], dict):
                raise ValueError(f"Invalid config in {policy['id']}")

            # Validate the detector and its configuration.
            self.registry.get_detector(policy["detector"])

            for key in ("patterns", "exclusions"):
                values = policy["config"].get(key, [])

                if not isinstance(values, list):
                    raise ValueError(
                        f"{key} must be a list in {policy['id']}"
                    )

                for pattern in values:
                    try:
                        re.compile(pattern, re.IGNORECASE)
                    except (re.error, TypeError) as error:
                        raise ValueError(
                            f"Invalid regex in policy {policy['id']}"
                        ) from error

        return policies


    def audit(self, conversation):

        findings = []

        enabled_policies = [
            policy
            for policy in self.policies
            if policy["enabled"]
        ]

        for policy in enabled_policies:

            detector = self.registry.get_detector(
                policy["detector"]
            )

            results = detector.detect(conversation, policy)

            findings.extend(results)

        decision = self.decision_engine.decide(findings)

        return {
            "call_id": conversation.call_id,
            "status": decision["status"],
            "total_turns": len(conversation.conversation),
            "policies_checked": len(enabled_policies),
            "confirmed_violation_count": decision[
                "confirmed_violation_count"
            ],
            "review_count": decision["review_count"],
            "violation_count": decision["violation_count"],
            "violations": decision["violations"]
        }

    