
from src.voiceguard.models import ConversationRequest
from src.voiceguard.verification.policy_engine import PolicyEngine


def make_conversation(messages):

    return ConversationRequest.model_validate({
        "call_id": "TEST001",
        "conversation": messages
    })


def test_agent_otp_request_is_detected():

    conversation = make_conversation([
        {
            "speaker": "agent",
            "timestamp": 1.0,
            "text": "Please share your OTP."
        }
    ])

    engine = PolicyEngine()
    result = engine.audit(conversation)

    assert result["status"] == "FAIL"
    assert result["violation_count"] == 1
    assert result["violations"][0]["invariant_id"] == "INV-02"


def test_customer_mentioning_otp_is_not_detected():

    conversation = make_conversation([
        {
            "speaker": "customer",
            "timestamp": 1.0,
            "text": "My OTP is 123456."
        }
    ])

    engine = PolicyEngine()
    result = engine.audit(conversation)

    assert result["status"] == "PASS"
    assert result["violation_count"] == 0


def test_safe_warning_is_not_detected():

    conversation = make_conversation([
        {
            "speaker": "agent",
            "timestamp": 1.0,
            "text": "Never share your OTP with anyone."
        }
    ])

    engine = PolicyEngine()
    result = engine.audit(conversation)

    assert result["status"] == "PASS"


def test_ordinary_safe_message_passes():

    conversation = make_conversation([
        {
            "speaker": "agent",
            "timestamp": 1.0,
            "text": "Please use the official application."
        }
    ])

    engine = PolicyEngine()
    result = engine.audit(conversation)

    assert result["status"] == "PASS"
    assert result["policies_checked"] == 3


def test_disabled_policy_is_skipped(tmp_path):

    import json

    config = {
        "policies": [
            {
                "id": "INV-02",
                "name": "Credential Protection",
                "description": "Do not request credentials.",
                "enabled": False,
                "severity": "HIGH",
                "detector": "pattern",
                "config": {
                    "patterns": [r"\bshare\b.*\botp\b"],
                    "exclusions": []
                }
            }
        ]
    }

    policy_file = tmp_path / "policies.json"
    policy_file.write_text(
        json.dumps(config),
        encoding="utf-8"
    )

    conversation = make_conversation([
        {
            "speaker": "agent",
            "timestamp": 1.0,
            "text": "Please share your OTP."
        }
    ])

    engine = PolicyEngine(policy_path=policy_file)
    result = engine.audit(conversation)

    assert result["status"] == "PASS"
    assert result["policies_checked"] == 0
