from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from fastapi import FastAPI, HTTPException, Query, Request
from pydantic import BaseModel

from .providers.base import ToolSpec
from .tool_registry import build_registry


class ToolCall(BaseModel):
    toolCallId: str
    input: Dict[str, Any] = {}


class VapiRequest(BaseModel):
    toolCallList: List[ToolCall]


class ToolExecuteResponse(BaseModel):
    data: Dict[str, Any]
    error: Optional[str] = None
    successful: bool
    log_id: Optional[str] = None
    session_info: Optional[Any] = None



def execute_call(
    tool_name: str,
    call: ToolCall,
    connected_account_id: Optional[str] = None,
) -> Dict[str, Any]:
    registry = build_registry(connected_account_id)
    spec = registry.get(tool_name)

    if spec is None:
        return {"toolCallId": call.toolCallId, "error": f"tool '{tool_name}' not found"}

    result = spec.handler(**(call.input or {}))

    if hasattr(result, "__await__"):
        # allow async handlers; FastAPI will await below
        return result  # type: ignore[return-value]

    return result  # type: ignore[return-value]


app = FastAPI()


@app.post("/tools/{tool_name}")
async def invoke_tool(tool_name: str, payload: VapiRequest, request: Request) -> Dict[str, Any]:
    results: List[Dict[str, Any]] = []
    connected_account_id = request.query_params.get("connected_account_id")

    if not connected_account_id:
        raise HTTPException(
            status_code=400,
            detail="connected_account_id query parameter is required on tool execution",
        )

    for call in payload.toolCallList:
        handler_result = execute_call(
            tool_name,
            call,
            connected_account_id=connected_account_id,
        )
        if hasattr(handler_result, "__await__"):
            handler_result = await handler_result  # type: ignore[assignment]
        envelope = ToolExecuteResponse(**handler_result)
        results.append({"toolCallId": call.toolCallId, "result": envelope.model_dump()})

    return {"results": results}


def _build_tool_views(specs: List[ToolSpec]) -> Tuple[List[Dict[str, Any]], Dict[str, List[Dict[str, Any]]]]:
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    tool_list: List[Dict[str, Any]] = []

    for spec in specs:
        tool_info = {
            "name": spec.name,
            "description": spec.description,
            "parameters": spec.parameters,
            "transport_hint": spec.transport_hint,
            "provider": spec.provider,
        }
        tool_list.append(tool_info)
        provider_key = spec.provider or "unknown"
        grouped.setdefault(provider_key, []).append(tool_info)

    return tool_list, grouped


@app.get("/tools")
async def list_tools(
    tools: Optional[str] = Query(None, description="Comma separated tool names to include"),
    connected_account_id: Optional[str] = Query(
        None, description="Override the connected_account_id used by the providers"
    ),
) -> Dict[str, Any]:
    if not connected_account_id:
        raise HTTPException(status_code=400, detail="connected_account_id query parameter is required")
    registry = build_registry(connected_account_id)
    allowed = tools.split(",") if tools else None
    specs = registry.specs(allowed)
    tool_list, grouped = _build_tool_views(specs)
    return {"tools": tool_list, "by_provider": grouped}


@app.get("/tools/by-provider")
async def tools_by_provider(
    tools: Optional[str] = Query(None, description="Comma separated tool names to include"),
    connected_account_id: Optional[str] = Query(
        None, description="Override the connected_account_id used by the providers"
    ),
) -> Dict[str, Dict[str, List[Dict[str, Any]]]]:
    if not connected_account_id:
        raise HTTPException(status_code=400, detail="connected_account_id query parameter is required")
    registry = build_registry(connected_account_id)
    allowed = tools.split(",") if tools else None
    _, grouped = _build_tool_views(registry.specs(allowed))
    return {"by_provider": grouped}


__all__ = ["app", "invoke_tool"]
