from __future__ import annotations

import logging
import os
from typing import Any, Dict, Optional, List

from dotenv import load_dotenv

from composio import Composio
from composio_client import AsyncComposio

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
        tool: str,
        arguments: Dict[str, Any],
        connected_account_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        raw: dict = await self._async_client.tools.execute(
            tool_slug=tool,
            arguments=arguments,
            connected_account_id=connected_account_id,
            version="20251208_01"
        )
        return raw

    def list_tools_for_vapi(self, toolkits: List[str] = None, tools: list[str] = None) -> List[Dict[str, Any]]:
        base_url = os.getenv("AIOS_VAPI_BASE_URL", "http://localhost:8000")
        connected_account_id = os.getenv("AIOS_CONNECTED_ACCOUNT_ID")
        if not connected_account_id:
            raise ValueError("AIOS_CONNECTED_ACCOUNT_ID is required to build Vapi server URLs")
        if tools and toolkits:
            raise ValueError("Provide either 'tools' or 'toolkits', not both")
        user_id = os.getenv("AIOS_USER_ID", "default_user")

        raw_tools = self._sync_client.tools.get(
            toolkits=toolkits,
            tools=tools,
            user_id=user_id,
            limit=1000
        )

        def _clean_schema(params: Dict[str, Any]) -> Dict[str, Any]:
            if not params:
                return {"type": "object", "properties": {}, "required": []}


            properties = params.get("properties") or {}
            required = params.get("required") or []

            clean_props = {}
            for k, v in properties.items():
                if not isinstance(v, dict):
                    continue
                clean_props[k] = {
                    "type": v.get("type", "string"),
                    "description": v.get("description", ""),
                }
                if "enum" in v:
                    clean_props[k]["enum"] = v["enum"]

            return {
                "type": "object",
                "properties": clean_props,
                "required": required
            }

        vapi_tools: List[Dict[str, Any]] = []
        for tool in raw_tools:
            tool_dict = tool.model_dump() if hasattr(tool, "model_dump") else tool
            fn_block = tool_dict.get("function") or {}

            name = fn_block.get("name") or tool_dict.get("name")
            description = fn_block.get("description") or tool_dict.get("description", "")

            # Composio sometimes puts params in 'parameters' or 'input_parameters'
            # function.parameters is usually the standard OpenAI schema location
            raw_params = (
                fn_block.get("parameters")
                or tool_dict.get("input_parameters")
                or tool_dict.get("parameters")
                or {}
            )

            cleaned_params = _clean_schema(raw_params)

            if not name:
                continue

            vapi_tools.append(
                {
                    "type": "function",
                    "function": {
                        "name": name,
                        "description": description,
                        "parameters": cleaned_params,
                    },
                    "server": {
                        "url": f"{base_url.rstrip('/')}/vapi/tool-calls?connected_account_id={connected_account_id}",
                    },
                    "maxTokens":20000,
                    "async":False,

                }
            )

        return vapi_tools


async def main():
    api_key = os.getenv("COMPOSIO_API_KEY")
    wrapper = ComposioWrapper(api_key=api_key)

    # # outlook_tools = await wrapper.list_tools(toolkits=["OUTLOOK"])
    print(wrapper.list_tools_for_vapi(toolkits=["OUTLOOK"]))
    # # print(outlook_tools)

    # print(await wrapper.execute_tool(
    #     tool="OUTLOOK_LIST_EVENTS",
    #     arguments={
    #         "timezone": "UTC",
    #     },
    #     connected_account_id=os.getenv("AIOS_CONNECTED_ACCOUNT_ID"),
    # ))

if __name__ == "__main__":
    import asyncio

    asyncio.run(main())

