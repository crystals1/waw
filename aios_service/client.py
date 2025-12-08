from __future__ import annotations

import logging
import os
from typing import Any, Dict, Optional

from composio import Composio
from composio_client import AsyncComposio
from dotenv import load_dotenv

logger = logging.getLogger(__name__)
load_dotenv()

class ComposioWrapper:
    """Async-only thin wrapper around the Composio SDK."""

    def __init__(self, api_key: Optional[str] = None):
        api_key = api_key or os.getenv("COMPOSIO_API_KEY")
        self._async_client = AsyncComposio(api_key=api_key)
        self._sync_client = Composio(api_key=api_key)

    async def execute_tool(
        self,
        slug: str,
        arguments: Dict[str, Any],
        connected_account_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        logger.debug(
            "Executing Composio tool",
            extra={"slug": slug, "arguments": arguments, "connected_account_id": connected_account_id},
        )
        raw = await self._async_client.tools.execute(
            tool_slug=slug,
            arguments=arguments,
            connected_account_id=connected_account_id,
        )
        return raw.model_dump() if hasattr(raw, "model_dump") else raw

    async def list_tools(
        self,
        toolkit_slugs: Optional[list[str]] = None,
    ) -> Dict[str, Any]:
        return self._sync_client.tools.get(
            user_id="haha",
            toolkits=toolkit_slugs,
            limit=100
        )

async def main():
    api_key = os.getenv("COMPOSIO_API_KEY")
    client = ComposioWrapper(api_key=api_key)
    outlook_tools = await client.list_tools(toolkit_slugs=["OUTLOOK"])
    print(outlook_tools)


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
