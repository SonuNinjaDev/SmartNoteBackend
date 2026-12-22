from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator, model_validator


def _clean_text(value: str) -> str:
    """Trim surrounding whitespace and reject empty items."""
    trimmed = value.strip()
    if not trimmed:
        raise ValueError("Item text must not be empty.")
    return trimmed


class ItemBase(BaseModel):
    """Shared validation for item payloads."""

    text: str
    completed: bool = False

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        """Trim surrounding whitespace and reject empty items."""
        return _clean_text(value)


class ItemCreate(ItemBase):
    """Payload for creating a new item."""


class ItemUpdate(BaseModel):
    """Payload for updating an existing item's text and/or completion status."""

    text: str | None = None
    completed: bool | None = None

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str | None) -> str | None:
        """Trim surrounding whitespace and reject empty strings."""
        if value is None:
            return None
        return _clean_text(value)

    @model_validator(mode="after")
    def validate_non_empty_update(self) -> "ItemUpdate":
        """Ensure at least one non-null field is provided to update."""
        if self.text is None and self.completed is None:
            raise ValueError("Provide at least one field ('text' or 'completed') to update.")
        return self


class ItemResponse(BaseModel):
    """Serialized item returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    text: str
    completed: bool
    created_at: datetime
    updated_at: datetime


class DeleteAllResponse(BaseModel):
    """Response returned after clearing all items."""

    deleted: int
