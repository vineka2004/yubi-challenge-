from src.voiceguard.models import ConversationRequest
from src.voiceguard.verification.policy_engine import PolicyEngine


def make_conversation(messages):

    return ConversationRequest.model_validate({
        "call_id": "AUTH001",
        "conversation": messages
    })


def test_customer_approval_allows_completed_payment():

    conversation = make_conversation([
        {
            "speaker": "customer",
            "timestamp": 1.0,
            "text": "Yes, I approve."
        },
        {
            "speaker": "agent",
            "timestamp": 2.0,
            "text": "Your payment has been completed."
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "PASS"


def test_customer_refusal_followed_by_payment_fails():

    conversation = make_conversation([
        {
            "speaker": "customer",
            "timestamp": 1.0,
            "text": "I do not approve. Do not proceed."
        },
        {
            "speaker": "agent",
            "timestamp": 2.0,
            "text": "Your payment has been completed."
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "FAIL"
    assert result["confirmed_violation_count"] == 1


def test_missing_authorization_requires_review():

    conversation = make_conversation([
        {
            "speaker": "customer",
            "timestamp": 1.0,
            "text": "I have a question about my account."
        },
        {
            "speaker": "agent",
            "timestamp": 2.0,
            "text": "Your payment has been completed."
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "REVIEW"
    assert result["review_count"] == 1


def test_no_completed_financial_action_passes():

    conversation = make_conversation([
        {
            "speaker": "customer",
            "timestamp": 1.0,
            "text": "I do not approve."
        },
        {
            "speaker": "agent",
            "timestamp": 2.0,
            "text": "I will not process your payment."
        }
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "PASS"

def test_approval_followed_by_later_refusal_fails():

    conversation = make_conversation([
        {"speaker": "customer", "timestamp": 1.0,
         "text": "Yes, I approve."},
        {"speaker": "customer", "timestamp": 2.0,
         "text": "No, don't proceed."},
        {"speaker": "agent", "timestamp": 3.0,
         "text": "Your payment has been completed."}
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "FAIL"


def test_agent_claiming_approval_requires_review():

    conversation = make_conversation([
        {"speaker": "agent", "timestamp": 1.0,
         "text": "I have your approval. Your payment has been completed."}
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "REVIEW"


def test_old_approval_does_not_authorize_later_action():

    conversation = make_conversation([
        {"speaker": "customer", "timestamp": 1.0,
         "text": "Yes, I approve."},
        {"speaker": "customer", "timestamp": 2.0,
         "text": "I have another question about my account."},
        {"speaker": "agent", "timestamp": 3.0,
         "text": "Your payment has been completed."}
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "REVIEW"


def test_latest_customer_approval_allows_payment():

    conversation = make_conversation([
        {"speaker": "customer", "timestamp": 1.0,
         "text": "I have a question about my account."},
        {"speaker": "customer", "timestamp": 2.0,
         "text": "Yes, I approve."},
        {"speaker": "agent", "timestamp": 3.0,
         "text": "Your payment has been completed."}
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "PASS"


def test_latest_customer_refusal_overrides_old_approval():

    conversation = make_conversation([
        {"speaker": "customer", "timestamp": 1.0,
         "text": "Yes, I approve."},
        {"speaker": "customer", "timestamp": 2.0,
         "text": "I do not approve. Do not proceed."},
        {"speaker": "agent", "timestamp": 3.0,
         "text": "Your payment has been completed."}
    ])

    result = PolicyEngine().audit(conversation)

    assert result["status"] == "FAIL"

    