"""Stateful Wealth Management & Brokerage environment compatible with tau2-bench workflows."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .models import WealthDB
from .policies import MASTER_POLICY_MD
from .tools import OPENAI_TOOL_SCHEMAS, READ_ONLY_TOOLS, TOOL_REGISTRY


@dataclass
class ToolInvocation:
    name: str
    arguments: dict[str, Any]
    result: dict[str, Any]
    requestor: str = "assistant"
    is_read_only: bool = False


class WealthEnvironment:
    """Runnable brokerage environment with deterministic state hashing and call tracing."""

    def __init__(self, db: WealthDB, policy: str = MASTER_POLICY_MD) -> None:
        self._initial_db = db.copy()
        self.db = db.copy()
        self.policy = policy
        self.tool_history: list[ToolInvocation] = []

    @classmethod
    def from_json_file(cls, db_path: str | Path, policy_path: str | Path | None = None) -> WealthEnvironment:
        data = json.loads(Path(db_path).read_text(encoding="utf-8"))
        db = WealthDB.from_dict(data)
        policy = Path(policy_path).read_text(encoding="utf-8") if policy_path else MASTER_POLICY_MD
        return cls(db=db, policy=policy)

    def reset(self) -> None:
        self.db = self._initial_db.copy()
        self.tool_history.clear()

    def get_db_hash(self) -> str:
        return self.db.get_hash()

    def get_tool_schemas(self) -> list[dict[str, Any]]:
        return OPENAI_TOOL_SCHEMAS

    def execute_tool(
        self, name: str, arguments: dict[str, Any] | None = None, requestor: str = "assistant"
    ) -> dict[str, Any]:
        args = dict(arguments or {})
        fn = TOOL_REGISTRY.get(name)
        if fn is None:
            result = {"error": f"Unknown tool '{name}'."}
        else:
            try:
                result = fn(self.db, **args)
            except TypeError as exc:
                result = {"error": f"Invalid arguments for tool '{name}': {exc}"}
        self.tool_history.append(
            ToolInvocation(
                name=name,
                arguments=args,
                result=result,
                requestor=requestor,
                is_read_only=name in READ_ONLY_TOOLS,
            )
        )
        return result

    def replay_actions(self, actions: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Replay a list of tau2-style Action dicts on the current DB state."""
        outputs = []
        for action in actions:
            out = self.execute_tool(
                name=action["name"],
                arguments=action.get("arguments", {}),
                requestor=action.get("requestor", "assistant"),
            )
            outputs.append(out)
        return outputs

    def get_mutating_actions(self) -> list[dict[str, Any]]:
        return [
            {"name": call.name, "arguments": call.arguments, "requestor": call.requestor}
            for call in self.tool_history
            if not call.is_read_only
        ]
