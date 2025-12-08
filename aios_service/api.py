from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional, Annotated

from fastapi import FastAPI, HTTPException, Request
from fastapi.params import Depends
from pydantic import BaseModel

from .client import ComposioWrapper


class ToolCall(BaseModel):
    """
    Represents a single tool call from Vapi.
    Ref: https://docs.vapi.ai/tools/custom-tools#request-format
    """
    id: str
    type: str = "function"
    function: Dict[str, Any] = {}



class VapiMessage(BaseModel):
    """The nested 'message' object in the Vapi payload."""
    type: str
    toolCallList: List[ToolCall] = []


class VapiRequest(BaseModel):
    """Top-level Vapi webhook request."""
    message: VapiMessage


class VapiToolCallsEnvelope(BaseModel):
    message: Dict[str, Any]


class ToolExecuteResponse(BaseModel):
    data: Dict[str, Any]
    error: Optional[str] = None
    successful: bool
    log_id: Optional[str] = None
    session_info: Optional[Any] = None


class ToolListRequest(BaseModel):
    """Payload for listing Vapi-ready tools by slug."""

    toolkits: Optional[List[str]] = None
    tools: Optional[List[str]] = None

app = FastAPI()

def get_composio_wrapper():
    composiowrapper = ComposioWrapper()

    return composiowrapper


@app.post("/vapi/tools")
async def list_vapi_tools(
    payload: ToolListRequest,
    composio: Annotated[ComposioWrapper, Depends(dependency=get_composio_wrapper)],
):
    # Require at least one of toolkits or tools to be provided
    if not payload.toolkits and not payload.tools:
        raise HTTPException(
            status_code=400,
            detail="Either 'toolkits' or 'tools' must be provided",
        )
    if payload.toolkits and payload.tools:
        raise HTTPException(
            status_code=400,
            detail="Provide either 'toolkits' or 'tools', not both",
        )

    try:
        tools = composio.list_tools_for_vapi(toolkits=payload.toolkits, tools=payload.tools)
    except ValueError as exc:
        # Bubble up missing env vars or similar configuration issues as 400s
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {"tools": tools}
@app.post("/vapi/tool-calls")
async def handle_vapi_tool_calls(payload: VapiToolCallsEnvelope, request: Request, composio: Annotated[ComposioWrapper,Depends(dependency=get_composio_wrapper)]) -> Dict[str, Any]:
    connected_account_id = request.query_params.get("connected_account_id")

    if not connected_account_id:
        raise HTTPException(
            status_code=400,
            detail="connected_account_id query parameter is required on tool execution",
        )

    message = payload.message or {}
    tool_calls = message.get("toolCallList") or []
    if not tool_calls:
        raise HTTPException(
            status_code=400,
            detail="No tool calls found in Vapi payload",
        )

    async def process_tool_call(call: Dict[str, Any]) -> Dict[str, Any]:
        name = call.get("name")
        tool_call_id = call.get("id") or call.get("toolCallId")

        if not name:
            return {"toolCallId": tool_call_id, "error": "tool call missing function name"}

        try:
            handler_result = await composio.execute_tool(
                tool=name,
                arguments=call.get("arguments") or {},
                connected_account_id=connected_account_id,
            )
            envelope = ToolExecuteResponse(**handler_result)
            return {"toolCallId": tool_call_id, "result": envelope.model_dump()}
        except Exception as e:
            return {"toolCallId": tool_call_id, "error": str(e)}

    results = await asyncio.gather(*(process_tool_call(call) for call in tool_calls))
    return {"results": list(results)}

__all__ = ["app"]
