
import json
from pathlib import Path

from pydantic import ValidationError

from src.voiceguard.models import ConversationRequest


def parse_transcript(data: dict) -> ConversationRequest:
    """
    Validate a conversation dictionary
    and return a structured conversation object.
    """

    return ConversationRequest.model_validate(data)


def load_transcript(file_path: str) -> ConversationRequest:
    """
    Load a conversation from a JSON file.
    """

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Transcript file not found: {path}"
        )

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return parse_transcript(data)
