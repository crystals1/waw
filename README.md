# AIOS MCP / Vapi Bridge

Composable tool layer: providers declare tools once, and the registry serves both MCP and Vapi custom tools.

## Tooling surface

Provider-prefixed tool names to avoid collisions:

- Basic: `ping`, `list_providers`
- Gmail: `gmail_send_email`, `gmail_list_emails`, `gmail_get_email`
- Outlook mail: `outlook_send_email`, `outlook_list_emails`, `outlook_get_email`
- Google Calendar: `google_calendar_create_event`, `google_calendar_list_events`, `google_calendar_find_free_slots`
- Outlook Calendar: `outlook_calendar_create_event`, `outlook_calendar_list_events`, `outlook_calendar_find_free_slots`

Each tool has JSON schema defined in its provider `tool_specs`.

## Running the HTTP webhook server

```bash
pip install -e .
python main.py
# subset
AIOS_MCP_TOOLS=ping,gmail_send_email python main.py
```

## Running the webhook (per-tool HTTP endpoints)

`python main.py` starts uvicorn with `aios_service.http_api:app`. Set `AIOS_HTTP_HOST`, `AIOS_HTTP_PORT`, and `AIOS_UVICORN_RELOAD` as needed.

You can also run `uvicorn aios_service.http_api:app --host 0.0.0.0 --port 8000` directly.

Endpoints: `/tools/<tool_name>` expect Vapi `toolCallList` payload and return `{"results": [...]}`.
Attach `connected_account_id` as a query parameter on the server URL (e.g., `https://host/tools/gmail_send_email?connected_account_id=acct-xyz`) so the webhook knows which credentials to use when instantiating providers. Any request missing `connected_account_id` will be rejected with HTTP 400.

## Exporting Vapi custom-tool payloads

```bash
AIOS_VAPI_BASE_URL=http://localhost:8000 \
python scripts/export_vapi_tools.py
# subset
AIOS_MCP_TOOLS=ping,gmail_send_email python scripts/export_vapi_tools.py
```

Use each JSON entry to create a Vapi custom tool (one per MCP tool). The `server.url` already points at the matching webhook path.

## Listing tools

- From live server (HTTP): `AIOS_VAPI_BASE_URL=http://localhost:8000 python scripts/fetch_live_tools.py`
- From registry (no server call): `python scripts/list_mcp_tools.py`
- From a synthetic MCP client (fetch schema + optional tool call): `python scripts/mcp_client.py`
- `/tools` now returns `{"tools":[...],"by_provider":{"gmail":[...],"outlook":[...]}}`, so you can inspect the classification directly (use `fetch_live_tools.py` to print it raw).
- Dedicated classification endpoint: `GET /tools/by-provider` mirrors the grouped map (and accepts an optional `tools` query parameter).
- Both `/tools` and `/tools/by-provider` accept `connected_account_id` (required) and an optional `tools` filter so you can preview what each assistant (or connected account) will see before calling the tool.

## Configuration (env, prefix `AIOS_`)

| variable | default | description |
| --- | --- | --- |
| `AIOS_MCP_TOOLS` | _unset_ | comma list to limit tools for MCP/webhook/export |
| `AIOS_VAPI_BASE_URL` | `http://localhost:8000` | base URL used by export script and live fetch |
| `AIOS_DEFAULT_EMAIL_PROVIDER` | `gmail` | default email provider |
| `AIOS_DEFAULT_CALENDAR_PROVIDER` | `google_calendar` | default calendar provider |
| `AIOS_VERSION` | `0.1.0` | service version tag |
| `COMPOSIO_API_KEY` | _required_ | auth for Composio-backed tools |
| `AIOS_CONNECTED_ACCOUNT_ID` | _required_ | Composio connected account used by every provider |

## Code layout

- `main.py` – starts uvicorn running `aios_service.http_api:app`
- `aios_service/http_api.py` – FastAPI webhook for Vapi per-tool calls and a `/tools` listing endpoint
- `aios_service/tool_registry.py` – builds providers, aggregates ToolSpecs, exports Vapi payloads
- `aios_service/providers/` – abstract bases + Composio-backed Gmail/Outlook email & calendar providers
- `aios_service/client.py` – async Composio wrapper
- `scripts/export_vapi_tools.py` – emit Vapi custom tool definitions (requires `AIOS_CONNECTED_ACCOUNT_ID`)
- `scripts/mcp_client.py` – MCP-style client that fetches the `/tools` listing (grouped by provider) and can call `/tools/<name>` (requires `AIOS_CONNECTED_ACCOUNT_ID`)

## Notes

- No try/except blocks added by design.
- All handlers are async; webhook awaits them.
- Transport hints in `ToolSpec` align with `/tools/<name>` so exported Vapi payloads map directly to live endpoints.
