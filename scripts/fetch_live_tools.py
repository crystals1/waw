from __future__ import annotations

import json
import os
from urllib.parse import urlencode
from urllib.request import urlopen, Request

from dotenv import load_dotenv

load_dotenv()

def main() -> None:
    base_url = os.getenv("AIOS_VAPI_BASE_URL", "http://localhost:8000")
    tools_env = os.getenv("AIOS_MCP_TOOLS")
    connected_account_id = os.getenv("AIOS_CONNECTED_ACCOUNT_ID")

    params = {}
    if tools_env:
        params["tools"] = tools_env
    if connected_account_id:
        params["connected_account_id"] = connected_account_id

    if "connected_account_id" not in params:
        raise SystemExit("AIOS_CONNECTED_ACCOUNT_ID is required to fetch live tools.")

    query = f"?{urlencode(params)}" if params else ""
    url = f"{base_url.rstrip('/')}/tools{query}"

    req = Request(url, headers={"Accept": "application/json"})
    with urlopen(req) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
