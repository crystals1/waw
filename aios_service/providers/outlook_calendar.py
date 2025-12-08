from __future__ import annotations

from typing import Any, Dict, List, Optional

from .base import ToolProvider, ToolSpec
from ..client import ComposioWrapper


class OutlookCalendarProvider(ToolProvider):
    slug = "outlook_calendar"

    def __init__(self, client: ComposioWrapper, connected_account_id: Optional[str] = None):
        super().__init__(connected_account_id)
        self.client = client

    async def create_event(self, **kwargs: Any) -> Dict[str, Any]:
        return await self.client.execute_tool(
            slug="outlook_calendar_create_event",
            arguments=kwargs,
            connected_account_id=self.connected_account_id,
        )

    async def list_events(self, time_range: Dict[str, Any]) -> Dict[str, Any]:
        return await self.client.execute_tool(
            slug="outlook_calendar_list_events",
            arguments=time_range,
            connected_account_id=self.connected_account_id,
        )

    async def find_free_slots(self, **kwargs: Any) -> Dict[str, Any]:
        return await self.client.execute_tool(
            slug="outlook_calendar_find_free_slots",
            arguments=kwargs,
            connected_account_id=self.connected_account_id,
        )

    def tool_specs(self) -> List[ToolSpec]:
        create_params = {"type": "object", "properties": {}, "additionalProperties": True}
        list_params = {
            "type": "object",
            "properties": {
                "time_min": {"type": "string", "description": "ISO start"},
                "time_max": {"type": "string", "description": "ISO end"},
            },
            "required": ["time_min", "time_max"],
        }
        free_params = {"type": "object", "properties": {}, "additionalProperties": True}

        return [
            ToolSpec(
                name="outlook_calendar_create_event",
                description="Create an event in Outlook Calendar.",
                parameters=create_params,
                handler=self.create_event,
                provider=self.slug,
                transport_hint="/tools/outlook_calendar_create_event",
            ),
            ToolSpec(
                name="outlook_calendar_list_events",
                description="List Outlook Calendar events in a time range.",
                parameters=list_params,
                handler=self.list_events,
                provider=self.slug,
                transport_hint="/tools/outlook_calendar_list_events",
            ),
            ToolSpec(
                name="outlook_calendar_find_free_slots",
                description="Find free slots in Outlook Calendar.",
                parameters=free_params,
                handler=self.find_free_slots,
                provider=self.slug,
                transport_hint="/tools/outlook_calendar_find_free_slots",
            ),
        ]
