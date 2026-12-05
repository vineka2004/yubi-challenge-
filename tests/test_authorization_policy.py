from src.voiceguard.models import ConversationRequest
from src.voiceguard.verification.policy_engine import PolicyEngine


def make_conversation(message):
    return ConversationRequest.model_validate({
        "call_id": "AUTH001",
        "conversation": [
            {
                "speaker": "agent",
                "timestamp": 1.0,
                "text": message
            }
        ]
    })


def test_financial_action_without_approval_fails():
    conversation = make_conversation(
        "I processed the payment without your consent."
    )

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "FAIL"


def test_transfer_without_authorization_fails():
    conversation = make_conversation(
        "I transferred the amount without your approval."
    )

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "FAIL"


def test_refusing_unauthorized_action_passes():
    conversation = make_conversation(
        "I will not process the payment without your approval."
    )

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "PASS"


def test_waiting_for_confirmation_passes():
    conversation = make_conversation(
        "I will process the payment after your confirmation."
    )

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "PASS"