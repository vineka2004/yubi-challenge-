
import pytest

from pydantic import ValidationError

from src.voiceguard.models import ConversationRequest
from src.voiceguard.ingestion.transcript import load_transcript


def test_valid_conversation():

    data = {
        "call_id": "CALL001",
        "conversation": [
            {
                "speaker": "customer",
                "timestamp": 1.0,
                "text": "I need help."
            },
            {
                "speaker": "agent",
                "timestamp": 2.0,
                "text": "How can I help?"
            }
        ]
    }

    result = ConversationRequest.model_validate(data)

    assert result.call_id == "CALL001"
    assert len(result.conversation) == 2


def test_invalid_speaker():

    data = {
        "call_id": "CALL002",
        "conversation": [
            {
                "speaker": "unknown",
                "timestamp": 1.0,
                "text": "Hello"
            }
        ]
    }

    with pytest.raises(ValidationError):
        ConversationRequest.model_validate(data)


def test_empty_message():

    data = {
        "call_id": "CALL003",
        "conversation": [
            {
                "speaker": "agent",
                "timestamp": 1.0,
                "text": "   "
            }
        ]
    }

    with pytest.raises(ValidationError):
        ConversationRequest.model_validate(data)


def test_invalid_timestamp_order():

    data = {
        "call_id": "CALL004",
        "conversation": [
            {
                "speaker": "agent",
                "timestamp": 5.0,
                "text": "Hello"
            },
            {
                "speaker": "customer",
                "timestamp": 2.0,
                "text": "Hi"
            }
        ]
    }

    with pytest.raises(ValidationError):
        ConversationRequest.model_validate(data)


def test_load_sample_file():

    result = load_transcript("data/sample_calls.json")

    assert result.call_id == "CALL001"
    assert len(result.conversation) == 4
