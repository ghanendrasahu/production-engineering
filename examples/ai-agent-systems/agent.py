"""Reference agent orchestrator skeleton.

Provider-agnostic: implement ``LLMClient.decide`` for your gateway (OpenAI,
Anthropic, vLLM, Bedrock...). Everything else — budgets, idempotency, approvals,
tool allowlists, per-tool deadlines, audit logs, and kill switch — is real.

The demo has no network dependency. A production deployment supplies its own
LLM client and durable tool/idempotency stores.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Literal

from pydantic import BaseModel


class AgentAction(BaseModel):
    kind: Literal["tool", "finish"]
    tool: str | None = None
    args: dict[str, Any] | None = None
    final_answer: str | None = None


class BudgetExceeded(Exception):
    pass


class KilledBySwitch(Exception):
    pass


class ToolDenied(Exception):
    pass


class ToolTimeout(Exception):
    pass


@dataclass
class RunState:
    run_id: str
    task: str
    steps: int = 0
    tool_calls: int = 0
    tokens_used: int = 0
    cost_usd: float = 0.0
    started: float = field(default_factory=time.time)
    journal: list[dict] = field(default_factory=list)
    done: bool = False


KILL_SWITCH = {
    "halted": False
}  # prod: feature flag store; flip = halt new runs + cancel in-flight


def is_killed() -> bool:
    return KILL_SWITCH.get("halted", False)


REDACT_KEYS = {"token", "password", "secret", "api_key", "authorization", "cookie"}


def redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: ("<redacted>" if key.lower() in REDACT_KEYS else redact(item))
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


class AuditLog:
    """Small JSONL audit sink; production uses the same events in your log stack."""

    def __init__(self, path: str | None = None, sink: Callable[[dict], None] | None = None):
        self.path = path
        self.sink = sink

    def emit(self, event: str, **fields: Any) -> None:
        record = {
            "ts": time.time(),
            "event": event,
            **redact(fields),
        }
        if self.sink is not None:
            self.sink(record)
            return
        line = json.dumps(record, sort_keys=True, ensure_ascii=False)
        if self.path:
            with open(self.path, "a", encoding="utf-8") as handle:
                handle.write(line + "\n")
        else:
            print(line, flush=True)


class Budget:
    def __init__(
        self,
        max_steps: int = 25,
        max_wall_time_s: float = 300,
        max_tokens: int = 200_000,
        max_cost_usd: float = 0.50,
        max_tool_calls: int = 50,
    ):
        self.max_steps, self.max_wall_time_s = max_steps, max_wall_time_s
        self.max_tokens, self.max_cost_usd = max_tokens, max_cost_usd
        self.max_tool_calls = max_tool_calls

    def check(self, s: RunState) -> None:
        if s.steps >= self.max_steps:
            raise BudgetExceeded("max_steps")
        if s.tool_calls >= self.max_tool_calls:
            raise BudgetExceeded("max_tool_calls")
        if time.time() - s.started > self.max_wall_time_s:
            raise BudgetExceeded("wall_time")
        if s.tokens_used >= self.max_tokens:
            raise BudgetExceeded("tokens")
        if s.cost_usd >= self.max_cost_usd:
            raise BudgetExceeded("cost")

    def check_after_charge(self, s: RunState) -> None:
        """Reject a decision that pushed token/cost spend over the limit.

        Step and tool-call limits are checked before the next decision, so a
        one-step run can still finish on its final allowed step.
        """

        if s.tokens_used > self.max_tokens:
            raise BudgetExceeded("tokens")
        if s.cost_usd > self.max_cost_usd:
            raise BudgetExceeded("cost")


APPROVAL_TOOLS = {"send_email", "charge_card", "delete_records", "deploy"}


def policy_gate(
    action: AgentAction,
    state: RunState,
    executor: "ToolExecutor | None" = None,
) -> None:
    if action.kind != "tool":
        return
    if not action.tool:
        raise ToolDenied("tool action has no tool name")
    if executor is not None and action.tool not in executor.allowed_tools:
        raise ToolDenied(f"tool not allowed: {action.tool}")
    if action.tool in APPROVAL_TOOLS:
        approved = human_approve(
            action, state
        )  # prod: UI + queue signal; timeout = auto-abort
        if not approved:
            raise KilledBySwitch(f"approval rejected for {action.tool}")


def human_approve(action: AgentAction, state: RunState) -> bool:
    # reference impl for demo — always routes to a human in real deployments
    print(
        f"[APPROVAL REQUIRED] run={state.run_id} tool={action.tool} args={action.args}"
    )
    return os.environ.get("AGENT_AUTO_APPROVE") == "1"


class LLMClient:
    async def decide(self, state: RunState) -> tuple[AgentAction, int, float]:
        raise NotImplementedError  # return (action, tokens_used, cost_usd)


class ToolExecutor:
    def __init__(
        self,
        tools: dict[str, Callable[..., Any]],
        *,
        allowed_tools: set[str] | None = None,
        timeout_s: float = 30.0,
        max_args_bytes: int = 10_000,
    ):
        self.tools = tools
        # Default-deny anything not explicitly registered. Pass a narrower
        # allowlist to deny registered-but-not-permitted tools.
        self.allowed_tools = (
            set(tools) if allowed_tools is None else set(allowed_tools) & set(tools)
        )
        self.timeout_s = timeout_s
        self.max_args_bytes = max_args_bytes
        self._seen: dict[str, Any] = {}  # prod: Redis SET NX PX idempotency keys

    async def execute(self, action: AgentAction, state: RunState) -> Any:
        if not action.tool or action.tool not in self.allowed_tools:
            raise ToolDenied(f"tool not allowed: {action.tool}")
        args = action.args or {}
        encoded = json.dumps(args, sort_keys=True, default=str)
        if len(encoded.encode("utf-8")) > self.max_args_bytes:
            raise ValueError("tool arguments exceed max_args_bytes")
        key = hashlib.sha256(
            f"{state.run_id}:{state.steps}:{action.tool}:{encoded}".encode()
        ).hexdigest()
        if key in self._seen:
            return {"status": "duplicate_suppressed", "result": self._seen[key]}
        try:
            result = await asyncio.wait_for(
                asyncio.to_thread(self.tools[action.tool], **args),
                timeout=self.timeout_s,
            )
        except asyncio.TimeoutError as exc:
            raise ToolTimeout(f"tool {action.tool} exceeded {self.timeout_s}s") from exc
        self._seen[key] = result
        return result


async def run(
    task: str,
    llm: LLMClient,
    executor: ToolExecutor,
    budget: Budget | None = None,
    llm_timeout_s: float = 120.0,
    audit: AuditLog | None = None,
) -> RunState:
    budget = budget or Budget()
    state = RunState(run_id=hashlib.sha256(os.urandom(16)).hexdigest()[:16], task=task)
    audit = audit or AuditLog()
    audit.emit("run_start", run_id=state.run_id, task=task)

    while not state.done:
        if is_killed():
            audit.emit("run_blocked", run_id=state.run_id, reason="kill_switch")
            raise KilledBySwitch("kill switch active")
        try:
            budget.check(state)
        except BudgetExceeded as exc:
            audit.emit("budget_exceeded", run_id=state.run_id, reason=str(exc))
            raise
        action, tokens, cost = await asyncio.wait_for(
            llm.decide(state), timeout=llm_timeout_s
        )
        state.tokens_used += tokens
        state.cost_usd += cost
        state.steps += 1
        audit.emit(
            "decision",
            run_id=state.run_id,
            step=state.steps,
            action=action.model_dump(),
            tokens=tokens,
            cost_usd=cost,
        )
        try:
            budget.check_after_charge(state)  # charge first, then re-check
            policy_gate(action, state, executor)
        except (BudgetExceeded, KilledBySwitch, ToolDenied) as exc:
            audit.emit(
                "action_blocked",
                run_id=state.run_id,
                step=state.steps,
                reason=str(exc),
            )
            raise

        if action.kind == "finish":
            state.journal.append({"step": state.steps, "final": action.final_answer})
            state.done = True
            audit.emit(
                "run_finish",
                run_id=state.run_id,
                steps=state.steps,
                tool_calls=state.tool_calls,
                tokens=state.tokens_used,
                cost_usd=state.cost_usd,
            )
            break

        try:
            result = await executor.execute(action, state)
        except (ToolDenied, ToolTimeout, ValueError) as exc:
            audit.emit(
                "tool_error",
                run_id=state.run_id,
                step=state.steps,
                tool=action.tool,
                error=type(exc).__name__,
            )
            raise
        state.tool_calls += 1
        state.journal.append(
            {"step": state.steps, "action": action.model_dump(), "result": result}
        )
        audit.emit(
            "tool_result",
            run_id=state.run_id,
            step=state.steps,
            tool=action.tool,
            result=result,
        )
    return state
