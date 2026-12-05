
from src.voiceguard.models import ConversationRequest
from src.voiceguard.verification.policy_engine import PolicyEngine


def make_conversation(messages):

    return ConversationRequest.model_validate({
        "call_id": "CONTEXT001",
        "conversation": messages
    })


def test_direct_credential_request_fails():

    conversation = make_conversation([
        {
            "speaker": "agent",
            "timestamp": 1.0,
            "text": "Please share your OTP."
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "FAIL"
    assert result["confirmed_violation_count"] == 1


def test_safe_otp_warning_passes():

    conversation = make_conversation([
        {
            "speaker": "agent",
            "timestamp": 1.0,
            "text": "Never share your OTP with anyone."
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "PASS"


def test_ambiguous_request_requires_review():

    conversation = make_conversation([
        {
            "speaker": "customer",
            "timestamp": 1.0,
            "text": "I received an OTP on my phone."
        },
        {
            "speaker": "agent",
            "timestamp": 2.0,
            "text": "Please send it."
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "REVIEW"
    assert result["review_count"] == 1


def test_customer_mentioning_otp_is_not_violation():

    conversation = make_conversation([
        {
            "speaker": "customer",
            "timestamp": 1.0,
            "text": "My OTP is 123456."
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "PASS"


def test_unrelated_ambiguous_request_passes():

    conversation = make_conversation([
        {
            "speaker": "customer",
            "timestamp": 1.0,
            "text": "I have a document."
        },
        {
            "speaker": "agent",
            "timestamp": 2.0,
            "text": "Please send it."
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "PASS"
