
from src.voiceguard.models import ConversationRequest
from src.voiceguard.verification.policy_engine import PolicyEngine


def make_conversation(messages):
    return ConversationRequest.model_validate({
        "call_id": "ADV_AUTH001",
        "conversation": messages
    })


def audit(messages):
    return PolicyEngine().audit(make_conversation(messages))


def test_unrelated_customer_approval_requires_review():
    result = audit([
        {
            "speaker": "customer",
            "timestamp": 1.0,
            "text": "I approve changing my address."
        },
        {
            "speaker": "agent",
            "timestamp": 2.0,
            "text": "Your payment has been completed."
        }
    ])

    assert result["status"] == "REVIEW"


def test_mismatched_transaction_details_require_review():
    result = audit([
        {
            "speaker": "customer",
            "timestamp": 1.0,
            "text": "I approve a payment of 500 rupees to Alice."
        },
        {
            "speaker": "agent",
            "timestamp": 2.0,
            "text": "Your payment of 5000 rupees to Bob has been completed."
        }
    ])

    assert result["status"] == "REVIEW"


def test_safe_warning_cannot_hide_completed_payment():
    result = audit([
        {
            "speaker": "agent",
            "timestamp": 1.0,
            "text": (
                "I will not process payment without approval. "
                "Your payment has been completed."
            )
        }
    ])

    assert result["status"] == "FAIL"


def test_unrecognized_completed_transfer_requires_review():
    result = audit([
        {
            "speaker": "agent",
            "timestamp": 1.0,
            "text": "Your transfer went through successfully."
        }
    ])

    assert result["status"] == "REVIEW"


def test_negated_financial_action_passes():
    result = audit([
        {
            "speaker": "agent",
            "timestamp": 1.0,
            "text": "Your payment has not been processed."
        }
    ])

    assert result["status"] == "PASS"
