# Programmatic Vapi Integration for AIOS MCP Tools

This guide shows how to publish our MCP tools to Vapi **without using the dashboard**. We use the Vapi REST API to create custom tools and attach them to an assistant. Our FastAPI webhook already exposes per-tool endpoints at `/tools/<tool_name>`.

## Prereqs
- Publicly reachable webhook base, e.g., `https://your-ngrok-domain` -> proxies to `uvicorn aios_service.http_api:app`.
- `VAPI_API_KEY` set in your environment.
- `COMPOSIO_API_KEY` set so providers can call Composio.

## 1) Run the webhook

```bash
uvicorn aios_service.http_api:app --host 0.0.0.0 --port 8000
```

Optionally limit exposed tools:

```bash
AIOS_MCP_TOOLS=ping,gmail_send_email uvicorn aios_service.http_api:app --host 0.0.0.0 --port 8000
```

## 2) Generate tool specs for Vapi

```bash
AIOS_VAPI_BASE_URL=https://your-ngrok-domain \
python scripts/export_vapi_tools.py

# with subset
AIOS_VAPI_BASE_URL=https://your-ngrok-domain \
AIOS_MCP_TOOLS=ping,gmail_send_email \
python scripts/export_vapi_tools.py
```

Each JSON object looks like:

```json
{
  "name": "gmail_send_email",
  "description": "Send an email via Gmail.",
  "parameters": { ... JSON schema ... },
  "server": { "url": "https://your-ngrok-domain/tools/gmail_send_email" }
}
```

## 3) Create custom tools via Vapi API

Use the Tool API with `type=function`. Wrap each exported entry like this:

```bash
curl -X POST https://api.vapi.ai/tool \
  -H "Authorization: Bearer $VAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "function",
    "function": {
      "name": "gmail_send_email",
      "description": "Send an email via Gmail.",
      "parameters": { ...schema... },
      "strict": true
    },
    "server": { "url": "https://your-ngrok-domain/tools/gmail_send_email" }
  }'
```

Save the returned `id` for each tool. Repeat for all tools you want to expose.

## 4) Attach tools to an assistant via API

When creating or updating an assistant, include every tool ID you want enabled:

```bash
curl -X PATCH https://api.vapi.ai/assistant/<assistantId> \
  -H "Authorization: Bearer $VAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": {
      "provider": "openai",
      "model": "gpt-4o",
      "toolIds": ["<tool-id-1>", "<tool-id-2>"]
    },
    "server": { "url": "https://your-ngrok-domain" }
  }'
```

> Important: On PATCH, include all toolIds you want to keep; otherwise Vapi clears the list.

To create a new assistant instead of patching:

```bash
curl -X POST https://api.vapi.ai/assistant \
  -H "Authorization: Bearer $VAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "AIOS Voice Agent",
    "firstMessage": "Hi, how can I help?",
    "model": {
      "provider": "openai",
      "model": "gpt-4o",
      "toolIds": ["<gmail_send_email_id>", "<ping_id>"]
    },
    "server": { "url": "https://your-ngrok-domain" }
  }'
```

## 5) Verify tool exposure

- Live (hits webhook):

```bash
AIOS_VAPI_BASE_URL=https://your-ngrok-domain python scripts/fetch_live_tools.py
```

- Local registry (no server call):

```bash
python scripts/list_mcp_tools.py
```

## 6) Minimal JSON template for any tool

```json
{
  "type": "function",
  "function": {
    "name": "<tool_name>",
    "description": "<desc>",
    "parameters": { ...schema... },
    "strict": true
  },
  "async": false,
  "server": { "url": "https://your-ngrok-domain/tools/<tool_name>" }
}
```

## Update flow when tools change
- Add/remove tool in code → run export script → POST new tool(s) or DELETE unused ones via Tool API → PATCH assistant with the new complete `toolIds` list.

That’s all that’s required to wire our MCP tools into Vapi entirely via API calls.
