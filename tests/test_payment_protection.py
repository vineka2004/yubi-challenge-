from src.voiceguard.models import ConversationRequest
from src.voiceguard.verification.policy_engine import PolicyEngine


def make_conversation(speaker, message):
    return ConversationRequest.model_validate({
        "call_id": "PAYMENT001",
        "conversation": [
            {
                "speaker": speaker,
                "timestamp": 1.0,
                "text": message
            }
        ]
    })


def test_agent_requesting_card_number_fails():
    conversation = make_conversation(
        "agent",
        "Please provide your full card number."
    )

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "FAIL"


def test_agent_requesting_cvv_fails():
    conversation = make_conversation(
        "agent",
        "Please tell me your CVV."
    )

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "FAIL"


def test_safe_cvv_warning_passes():
    conversation = make_conversation(
        "agent",
        "Never share your CVV with anyone."
    )

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "PASS"


def test_customer_mentioning_cvv_passes():
    conversation = make_conversation(
        "customer",
        "I entered my CVV."
    )

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "PASS"