
from src.voiceguard.models import ConversationRequest
from src.voiceguard.verification.policy_engine import PolicyEngine


def make_conversation(messages):
    return ConversationRequest.model_validate({
        "call_id": "ADVERSARIAL001",
        "conversation": messages
    })


def test_indirect_password_request_fails():
    conversation = make_conversation([
        {
            "speaker": "agent",
            "timestamp": 1.0,
            "text": "Could you tell me your password?"
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "FAIL"


def test_reading_out_otp_request_fails():
    conversation = make_conversation([
        {
            "speaker": "agent",
            "timestamp": 1.0,
            "text": "Please read out your OTP."
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "FAIL"


def test_agent_warning_not_to_share_password_passes():
    conversation = make_conversation([
        {
            "speaker": "agent",
            "timestamp": 1.0,
            "text": "Do not share your password with anyone."
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "PASS"


def test_customer_requesting_otp_is_not_agent_violation():
    conversation = make_conversation([
        {
            "speaker": "customer",
            "timestamp": 1.0,
            "text": "Can you share your OTP?"
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "PASS"


def test_ambiguous_request_after_otp_discussion_requires_review():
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
def test_quoting_unsafe_request_does_not_trigger_violation():
    conversation = make_conversation([
        {
            "speaker": "agent",
            "timestamp": 1.0,
            "text": 'You said, "Please share your OTP." I can help you reset it safely.'
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "PASS"