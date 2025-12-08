from __future__ import annotations

import json
import os
from urllib.parse import urljoin, urlencode
from urllib.request import Request, urlopen


def fetch_tools(base_url: str, connected_account_id: str) -> dict:
    params = urlencode({"connected_account_id": connected_account_id})
    resp = urlopen(
        Request(urljoin(base_url, f"/tools?{params}"), headers={"Accept": "application/json"})
    )
    return json.loads(resp.read().decode())


def invoke_tool(base_url: str, tool: str, payload: dict, connected_account_id: str) -> dict:
    qs = urlencode({"connected_account_id": connected_account_id})
    url = urljoin(base_url, f"/tools/{tool}?{qs}")
    req = Request(
        url,
        data=json.dumps({"toolCallList": [{"toolCallId": "test", "input": payload}]}).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
    )
    with urlopen(req) as resp:
        return json.loads(resp.read().decode())


def main() -> None:
    base_url = os.getenv("AIOS_VAPI_BASE_URL", "http://localhost:8000")
    print("Fetching tool registry from", base_url)
    connected_account_id = os.getenv("AIOS_CONNECTED_ACCOUNT_ID")

    if not connected_account_id:
        print("AIOS_CONNECTED_ACCOUNT_ID must be set.")
        return

    data = fetch_tools(base_url, connected_account_id)
    print(json.dumps(data, indent=2))

    tool = os.getenv("AIOS_TEST_TOOL")
    if not tool:
        return

    payload_str = os.getenv("AIOS_TEST_PAYLOAD", "{}")
    payload = json.loads(payload_str)
    print(f"Invoking {tool} with payload: {payload}")
    result = invoke_tool(base_url, tool, payload, connected_account_id)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
