"""
Runtime — v3.0 核心编排引擎 (★ 新增)

这是 v2.0 缺失的最关键一层。
Runtime 读取 Router 输出的 RoutePlan，逐个 Phase 推进：
  1. 生成 Agent spawn 指令
  2. 等待 Agent 输出
  3. 运行 Hook 链
  4. 判 Gate
  5. 写 Passport
  6. 继续下一个 Phase 或 Halt

Runtime 不直接 spawn Agent（依赖 CodeBuddy Agent 工具），
而是输出结构化指令，让 LLM/用户按指令执行。

Usage:
    runtime = Runtime(passport_path, hook_registry)
    for event in runtime.execute(plan):
        if event.type == "spawn_agents":
            # LLM uses Agent tool to spawn agents
        elif event.type == "gate_result":
            # Display gate status
        elif event.type == "complete":
            # Done — show passport summary
"""

import json
import time
from typing import Generator, Optional, Any
from core.protocol import (
    RoutePlan, Phase, AgentSpec,
    GateResult, GateVerdict, HookResult,
    RuntimeEvent, timestamp_cst
)
from core.passport import PassportManager
from core.hook_registry import HookRegistry


class Runtime:
    """
    编排引擎。协程 yield 模式 —— 每个 yield 点等待外部介入。

    典型 WorkBuddy 使用方式：
        runtime = Runtime(...)
        events = runtime.execute(plan)

        for event in events:
            if event.type == "spawn_agents":
                # 调 CodeBuddy Agent 工具
                agent_outputs = spawn_agents(event.payload["agents"])
                event = events.send(agent_outputs)  # 注入 agent 输出
            elif event.type == "hook_result":
                # 打印 hook 结果
            elif event.type == "gate_result":
                # gate PASS/WARN/FAIL
            elif event.type == "ask_user":
                # 调 AskUserQuestion 等待用户
                user_response = ask_user(event.payload["message"])
                event = events.send(user_response)
            elif event.type == "complete":
                print(json.dumps(event.payload, ensure_ascii=False, indent=2))
                break
    """

    def __init__(self, passport_path: str, hook_registry: Optional[HookRegistry] = None):
        self.passport = PassportManager(passport_path)
        self.hooks = hook_registry or HookRegistry()
        self.state: dict[str, Any] = {
            "current_phase": None,
            "phase_outputs": {},
            "token_used": 0,
            "aborted": False
        }

    def execute(self, plan: RoutePlan) -> Generator[RuntimeEvent, Optional[dict], None]:
        """
        主循环。Yield RuntimeEvent，接收外部输入的 agent outputs。
        """
        if not plan.phases:
            yield RuntimeEvent(type="error", payload={"message": "Plan has no phases"})
            return

        # 初始化 Passport
        self.passport.create(plan)

        yield RuntimeEvent(
            type="plan_loaded",
            payload={
                "workflow": plan.workflow,
                "mode": plan.mode,
                "phases": len(plan.phases),
                "agents": plan.agent_count(),
                "token_budget": plan.estimated_tokens
            }
        )

        pass_total = 0
        warn_total = 0
        fail_total = 0

        for phase in plan.phases:
            # ── Step 1: blocking gate（用户确认）──
            if phase.blocking:
                user_response = yield RuntimeEvent(
                    type="ask_user",
                    phase_id=phase.id,
                    payload={
                        "phase": phase.name,
                        "message": f"Proceed to Phase '{phase.name}' ({phase.id})? "
                                   f"[{len(phase.agents)} agents, {phase.hard_cap or 'unlimited'} token cap]"
                    }
                )
                if user_response and not user_response.get("continue", True):
                    yield RuntimeEvent(
                        type="aborted",
                        phase_id=phase.id,
                        payload={"reason": "User declined to proceed"}
                    )
                    self.state["aborted"] = True
                    break

            # ── Step 2: 生成 Agent spawn 指令 ──
            spawn_instructions = self._build_spawn_commands(phase)
            yield RuntimeEvent(
                type="spawn_agents",
                phase_id=phase.id,
                payload={
                    "phase": phase.name,
                    "phase_id": phase.id,
                    "agents": spawn_instructions,
                    "parallel": any(a.parallel for a in phase.agents),
                    "hard_cap": phase.hard_cap
                }
            )

            # ── Step 3: 等待 agent 输出（外部注入）──
            agent_results = yield RuntimeEvent(
                type="awaiting_agent_output",
                phase_id=phase.id,
                payload={"agents": [a.id for a in phase.agents]}
            )

            # 提取 agent 输出
            phase_output = self._extract_output(agent_results)
            token_used = self._extract_token(agent_results)
            self.state["phase_outputs"][phase.id] = phase_output
            self.state["token_used"] += token_used

            # ── Step 4: 运行 Hook 链 ──
            hook_results = self.hooks.run_for_phase(
                phase_id=phase.id,
                phase_output=phase_output,
                passport=self.passport.passport,
                plan=plan,
                metadata={"token_used": token_used}
            )

            for hr in hook_results:
                yield RuntimeEvent(
                    type="hook_result",
                    phase_id=phase.id,
                    payload={
                        "hook_id": hr.hook_id,
                        "verdict": hr.verdict.value,
                        "severity": hr.severity.value,
                        "detail": hr.detail,
                        "duration_ms": hr.duration_ms
                    }
                )

            # ── Step 5: Gate 判定 ──
            gate = GateResult.from_hook_results(phase.id, hook_results)

            # ── Step 6: 写 Passport ──
            self.passport.record(phase.id, gate, hook_results, token_used)

            yield RuntimeEvent(
                type="gate_result",
                phase_id=phase.id,
                payload={
                    "phase": phase.name,
                    "verdict": gate.verdict.value,
                    "critical_failures": gate.critical_failures,
                    "warnings": gate.warnings,
                    "hooks_passed": sum(1 for h in hook_results if h.verdict == GateVerdict.PASS),
                    "hooks_total": len(hook_results)
                }
            )

            # Track stats
            if gate.verdict == GateVerdict.PASS:
                pass_total += 1
            elif gate.verdict == GateVerdict.WARN:
                warn_total += 1
            else:
                fail_total += 1

            # ── Step 7: 判定是否继续 ──
            if gate.should_halt():
                yield RuntimeEvent(
                    type="pipeline_halted",
                    phase_id=phase.id,
                    payload={
                        "reason": "Gate FAIL",
                        "critical_failures": gate.critical_failures,
                        "passport": self.passport.path,
                        "recommendation": f"Fix {len(gate.critical_failures)} critical issue(s) and re-run."
                    }
                )
                break

        # ── 完成 ──
        yield RuntimeEvent(
            type="complete",
            payload={
                "passport_summary": self.passport.summary(),
                "stats": {
                    "phases_passed": pass_total,
                    "phases_warned": warn_total,
                    "phases_failed": fail_total,
                    "total_token_used": self.state["token_used"],
                    "aborted": self.state["aborted"]
                },
                "passport_path": self.passport.path
            }
        )

    # ─── Helpers ───

    def _build_spawn_commands(self, phase: Phase) -> list[dict]:
        """将 Phase 的 AgentSpec 列表转为 spawn 指令"""
        commands = []
        for agent in phase.agents:
            cmd = {
                "agent_id": agent.id,
                "role": agent.role,
                "phase": phase.id,
                "inputs": agent.inputs,
                "outputs": agent.outputs,
                "parallel": agent.parallel,
                "tools": agent.tools,
                "max_rounds": agent.max_rounds,
            }
            if agent.gate:
                cmd["gate"] = agent.gate
            if agent.condition:
                cmd["condition"] = agent.condition
            commands.append(cmd)
        return commands

    def _extract_output(self, agent_results: Optional[dict]) -> str:
        """从外部注入的 agent results 中提取文本输出"""
        if not agent_results:
            return ""
        # agent_results 格式: {"agent_id": "output text", ...}
        if isinstance(agent_results, dict):
            outputs = []
            for k, v in agent_results.items():
                if isinstance(v, str):
                    outputs.append(f"[{k}]\n{v}")
                elif isinstance(v, dict) and "output" in v:
                    outputs.append(f"[{k}]\n{v['output']}")
            return "\n\n".join(outputs)
        return str(agent_results)

    def _extract_token(self, agent_results: Optional[dict]) -> int:
        """从 agent results 中提取 token 消耗"""
        if not agent_results:
            return 0
        total = 0
        if isinstance(agent_results, dict):
            for v in agent_results.values():
                if isinstance(v, dict):
                    total += v.get("tokens", 0) or v.get("token_used", 0)
        return total
