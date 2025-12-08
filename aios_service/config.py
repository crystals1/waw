from __future__ import annotations

import logging
import os
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from .models import ProviderConfig


logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """Service-level settings.

    Environment variables are the primary configuration surface so this remains
    deploy-friendly.
    """

    model_config = SettingsConfigDict(env_prefix="AIOS_", case_sensitive=False)

    default_email_provider: str = Field(default="gmail")
    default_calendar_provider: str = Field(default="google_calendar")
    service_version: str = Field(default=os.getenv("AIOS_VERSION", "0.1.0"))


@lru_cache
def get_settings() -> Settings:
    return Settings()


def load_provider_config() -> ProviderConfig:
    """Resolve provider preferences for the service."""

    settings = get_settings()
    cfg = ProviderConfig(
        preferred_email=settings.default_email_provider,
        preferred_calendar=settings.default_calendar_provider,
    )
    logger.debug("Loaded provider config", extra={"config": cfg.model_dump()})
    return cfg
