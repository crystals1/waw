from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from .client import ComposioWrapper
from .config import load_provider_config
from .providers import (
    GmailProvider,
    GoogleCalendarProvider,
    OutlookCalendarProvider,
    OutlookEmailProvider,
)
from .providers.base import ToolProvider, ToolSpec



class ToolRegistry:
    """Collects tool specs from all providers and supports subset selection."""

    def __init__(self, providers: Sequence[ToolProvider]):
        self._specs: Dict[str, ToolSpec] = {}
        for provider in providers:
            for spec in provider.tool_specs():
                self._specs[spec.name] = spec

    def specs(self, allowed: Optional[Sequence[str]] = None) -> List[ToolSpec]:
        if allowed is None:
            return list(self._specs.values())
        allowed_set = set(allowed)
        return [spec for name, spec in self._specs.items() if name in allowed_set]

    def names(self) -> List[str]:
        return list(self._specs.keys())

    def get(self, name: str) -> Optional[ToolSpec]:
        return self._specs.get(name)


def build_registry(connected_account_id: Optional[str] = None) -> ToolRegistry:
    if connected_account_id is None:
        raise ValueError("connected_account_id must be supplied for registry creation")
    cfg = load_provider_config()
    client = ComposioWrapper()

    email_providers: List[ToolProvider] = [
        GmailProvider(client, connected_account_id),
        OutlookEmailProvider(client, connected_account_id),
    ]

    calendar_providers: List[ToolProvider] = [
        GoogleCalendarProvider(client, connected_account_id),
        OutlookCalendarProvider(client, connected_account_id),
    ]
    preference_order = {
        cfg.preferred_email: 0,
        cfg.preferred_calendar: 1,
    }
    email_providers.sort(key=lambda prov: preference_order.get(prov.slug, len(preference_order)))
    calendar_providers.sort(
        key=lambda prov: preference_order.get(prov.slug, len(preference_order))
    )


    providers: List[ToolProvider] = [*email_providers, *calendar_providers]
    return ToolRegistry(providers)


def export_vapi_tools(
    base_url: str,
    tools: Optional[Sequence[str]] = None,
    connected_account_id: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Return Vapi custom tool definitions for the selected tools."""

    registry = build_registry(connected_account_id)
    payload: List[Dict[str, Any]] = []

    for spec in registry.specs(tools):
        payload.append(
            {
                "name": spec.name,
                "description": spec.description,
                "parameters": spec.parameters,
                "server": {"url": f"{base_url.rstrip('/')}{spec.transport_hint or ''}?connected_account_id={connected_account_id}"},
            }
        )

    return payload
