"""The shapes that cross the HTTP boundary for sessions."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

# The only legal versions we will accept. Bump these when the documents change.
EXPECTED_TERMS_VERSION = "2026-01-01"
EXPECTED_PRIVACY_VERSION = "2026-01-01"


class SessionRequest(BaseModel):
    """The three fields the terms gate sends us."""

    # A misspelled field is a client bug — reject it instead of guessing.
    model_config = ConfigDict(extra="forbid")

    # Bound the length here so an overlong value is a 422, not a DB error.
    terms_version: str = Field(min_length=1, max_length=32)
    privacy_version: str = Field(min_length=1, max_length=32)
    age_confirmed: Literal[True]  # false is rejected with 422 automatically


class SessionResponse(BaseModel):
    """What the browser gets back. The raw token is deliberately absent."""

    session_id: str
    display_name: str
    status: str
