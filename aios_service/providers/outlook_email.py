from __future__ import annotations

from typing import Any, Dict, List, Optional

from .base import ToolProvider, ToolSpec
from ..client import ComposioWrapper


class OutlookEmailProvider(ToolProvider):
    slug = "outlook"

    def __init__(self, client: ComposioWrapper, connected_account_id: Optional[str] = None):
        super().__init__(connected_account_id)
        self.client = client

    async def send_email(
        self,
        to: List[str],
        subject: str,
        body: str,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        attachments: Optional[List[str]] = None,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        payload = {
            "to": to,
            "subject": subject,
            "body": body,
            "cc": cc or [],
            "bcc": bcc or [],
            "attachments": attachments or [],
        }
        return await self.client.execute_tool(
            slug="outlook_send_email",
            arguments=payload,
            connected_account_id=self.connected_account_id,
        )

    async def list_emails(self, query: str, limit: int = 10) -> Dict[str, Any]:
        return await self.client.execute_tool(
            slug="outlook_list_messages",
            arguments={"query": query, "limit": limit},
            connected_account_id=self.connected_account_id,
        )

    async def get_email(self, email_id: str) -> Dict[str, Any]:
        return await self.client.execute_tool(
            slug="outlook_get_message",
            arguments={"message_id": email_id},
            connected_account_id=self.connected_account_id,
        )

    def tool_specs(self) -> List[ToolSpec]:
        send_params = {
            "type": "object",
            "required": ["to", "subject", "body"],
            "properties": {
                "to": {"type": "array", "items": {"type": "string"}},
                "subject": {"type": "string"},
                "body": {"type": "string"},
                "cc": {"type": "array", "items": {"type": "string"}},
                "bcc": {"type": "array", "items": {"type": "string"}},
                "attachments": {"type": "array", "items": {"type": "string"}},
            },
        }

        list_params = {
            "type": "object",
            "properties": {
                "query": {"type": "string", "default": ""},
                "limit": {"type": "integer", "default": 10, "minimum": 1},
            },
        }

        get_params = {
            "type": "object",
            "required": ["email_id"],
            "properties": {"email_id": {"type": "string"}},
        }

        return [
            ToolSpec(
                name="outlook_send_email",
                description="Send an email via Outlook.",
                parameters=send_params,
                handler=self.send_email,
                provider=self.slug,
                transport_hint="/tools/outlook_send_email",
            ),
            ToolSpec(
                name="outlook_list_emails",
                description="List recent Outlook messages matching a search query.",
                parameters=list_params,
                handler=self.list_emails,
                provider=self.slug,
                transport_hint="/tools/outlook_list_emails",
            ),
            ToolSpec(
                name="outlook_get_email",
                description="Get an Outlook message by id.",
                parameters=get_params,
                handler=self.get_email,
                provider=self.slug,
                transport_hint="/tools/outlook_get_email",
            ),
        ]
