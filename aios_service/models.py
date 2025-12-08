from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class ProviderConfig(BaseModel):
    """Provider routing preferences."""
    preferred_email: str = Field(
        default="gmail", description="slug of the email provider (gmail/outlook/etc.)"
    )
    preferred_calendar: str = Field(
        default="google_calendar",
        description="slug of the calendar provider (google_calendar/outlook_calendar)",
    )
    connected_account_id: Optional[str] = Field(
        None,
        description="Composio connected account id to use for tool execution",
    )
