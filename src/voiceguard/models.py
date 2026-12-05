
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator


class ConversationTurn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    speaker: Literal["agent", "customer"]

    timestamp: float | None = Field(
        default=None,
        ge=0,
        description="Timestamp in seconds from the beginning of the call"
    )

    text: str = Field(min_length=1)

    @field_validator("text")
    @classmethod
    def validate_text(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Conversation text cannot be empty")

        return value


class ConversationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    call_id: str = Field(min_length=1)
    conversation: list[ConversationTurn] = Field(min_length=1)

    @field_validator("call_id")
    @classmethod
    def validate_call_id(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Call ID cannot be empty")

        return value

    @model_validator(mode="after")
    def validate_timestamps(self):
        timestamps = [
            turn.timestamp
            for turn in self.conversation
            if turn.timestamp is not None
        ]

        if timestamps != sorted(timestamps):
            raise ValueError("Conversation timestamps must be chronological")

        return self





class BatchAuditRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    conversations: list[ConversationRequest] = Field(
        min_length=1,
        max_length=100,
        description="Between 1 and 100 calls per batch"
    )

    @model_validator(mode="after")
    def validate_unique_call_ids(self):
        call_ids = [
            conversation.call_id
            for conversation in self.conversations
        ]

        if len(call_ids) != len(set(call_ids)):
            raise ValueError("Duplicate call IDs are not allowed")

        return self
