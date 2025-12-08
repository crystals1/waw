from __future__ import annotations

import json
import os
from typing import List, Optional

from dotenv import load_dotenv

from aios_service.tool_registry import build_registry

load_dotenv()


def main() -> None:
    tools_env = os.getenv("AIOS_MCP_TOOLS")
    allowed: Optional[List[str]] = tools_env.split(",") if tools_env else None
    connected_account_id = os.getenv("AIOS_CONNECTED_ACCOUNT_ID")

    if not connected_account_id:
        print("AIOS_CONNECTED_ACCOUNT_ID is required to list tools.")
        return

    registry = build_registry(connected_account_id)
    specs = registry.specs(allowed)

    if allowed:
        missing = [name for name in allowed if registry.get(name) is None]
        if missing:
            print("Requested tools not found:", ", ".join(missing))
    print(specs)
    print("Tools available in MCP (after filtering):")
    for spec in specs:
        print(f"- {spec.name}: {spec.description}")
        print("  parameters:")
        print("  " + json.dumps(spec.parameters, indent=2).replace("\n", "\n  "))


if __name__ == "__main__":
    main()
