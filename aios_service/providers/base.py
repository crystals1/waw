from __future__ import annotations

import abc
from dataclasses import dataclass
from typing import Any, Awaitable, Callable, Dict, List, Optional


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: Dict[str, Any]
    handler: Callable[..., Awaitable[Dict[str, Any]]]
    provider: Optional[str] = None
    transport_hint: Optional[str] = None


class ToolProvider(abc.ABC):
    slug: str

    def __init__(self, connected_account_id: Optional[str] = None):
        self.connected_account_id = connected_account_id

    @abc.abstractmethod
    def tool_specs(self) -> List[ToolSpec]:
        ...
