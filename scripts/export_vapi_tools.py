from __future__ import annotations

import json
import os
from typing import List, Optional

from aios_service.tool_registry import export_vapi_tools


def main() -> None:
    base_url = os.getenv("AIOS_VAPI_BASE_URL", "http://localhost:8000")
    tools_env = os.getenv("AIOS_MCP_TOOLS")
    tools: Optional[List[str]] = tools_env.split(",") if tools_env else None
    connected_account_id = os.getenv("AIOS_CONNECTED_ACCOUNT_ID")

    if not connected_account_id:
        print("AIOS_CONNECTED_ACCOUNT_ID is required to export Vapi tools.")
        return

    payload = export_vapi_tools(
        base_url=base_url, tools=tools, connected_account_id=connected_account_id
    )
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
