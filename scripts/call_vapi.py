from __future__ import annotations

import json
import os
import sys
from typing import List

import requests


def _require_env(key: str) -> str:
    val = os.getenv(key)
    if not val:
        raise SystemExit(f"Missing required env var: {key}")
    return val


def fetch_tools(slugs: List[str]) -> list:
    if not slugs:
        return []

    base_url = os.getenv("AIOS_BASE_URL", "http://localhost:8000").rstrip("/")
    resp = requests.post(
        f"{base_url}/vapi/tools",
        json={"slugs": slugs},
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    return data.get("tools", [])


def build_payload(tools: list) -> dict:
    prompt = (
        "You are a concise retail assistant that helps callers choose and order a MacBook. "
        "Clarify their needs (size, chip, RAM, storage, budget), suggest 1-2 fits, and offer to place the order."
        "If the user asks for the manager Mahdi, use the outlook tools to find a suitable time in his calendar and schedule a call back."
    )

    return {
        "phoneNumberId": "975c8873-95de-4e8f-8ec0-4660a2082e16",
        "customer": {
            "name": "mahdi messai",
            "number": "+442039702126",
        },
        "assistant": {
            "transcriber": {
                "model": "flux-general-en",
                "language": "en",
                "provider": "deepgram",
                "eotThreshold": 0.7,
                "eotTimeoutMs": 5000,
            },
            "model": {
                "messages": [{"content": prompt, "role": "system"}],
                "provider": "openai",
                "model": os.getenv("VAPI_MODEL", "gpt-4.1"),
                "tools": tools,
                "temperature": 0.0,
                "maxTokens": 1500,
            },
            "voice": {"voiceId": "LrLmdJKFulHhIm3zTngO", "provider": "cartesia"},
            "firstMessage": "Hi Mahdi",
            "maxDurationSeconds": 2600,
        },
    }


def main() -> None:
    secret = _require_env("VAPI_SECRET_KEY")

    call_url = os.getenv("VAPI_CALL_URL")
    if not call_url:
        base = os.getenv("VAPI_BASE_URL", "https://api.vapi.ai").rstrip("/")
        call_url = f"{base}/v1/call"

    tool_slugs_env = os.getenv("VAPI_TOOL_SLUGS", "")
    tool_slugs = [slug.strip() for slug in tool_slugs_env.split(",") if slug.strip()]
    tools = fetch_tools(tool_slugs)

    payload = build_payload(tools)

    headers = {
        "Authorization": f"Bearer {secret}",
        "Content-Type": "application/json",
    }

    resp = requests.post(call_url, headers=headers, json=payload, timeout=15)
    try:
        resp.raise_for_status()
    except requests.HTTPError as exc:  # include body for easier debugging
        msg = f"Vapi call failed: {exc}\nResponse: {resp.text}"
        raise SystemExit(msg)

    print(json.dumps(resp.json(), indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - surface any issue plainly
        print(exc, file=sys.stderr)
        sys.exit(1)
