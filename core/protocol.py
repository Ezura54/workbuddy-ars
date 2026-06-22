"""
Protocol Layer — 所有组件的共享类型定义

v3.0 从 v2.0 的"野字典"升级为 dataclass 强类型。
所有组件（Router / Runtime / Hooks / Passport）引用同一套 Schema，
不再各自维护隐藏的数据结构。

Protocol version: 1
Last changed: 2026-06-22
"""

from dataclasses import dataclass, field, asdict
from enum import StrEnum
from typing import Optional, Any
import hashlib
import json
import time


# ═══════════════════════════════════════════════════════
# 枚举
# ═══════════════════════════════════════════════════════

class GateVerdict(StrEnum):
    """质量闸门判定结果"""
    PASS = "PASS"
    WARN = "WARN"
    FAIL = "FAIL"


class Severity(StrEnum):
    """严重级别"""
    CRITICAL = "CRITICAL"
    MAJOR = "MAJOR"
    MINOR = "MINOR"


class HookTrigger(StrEnum):
    """Hook 触发时机"""
    PRE_PHASE = "pre_phase"
    POST_PHASE = "post_phase"
    ON_GATE_FAIL = "on_gate_fail"


# ═══════════════════════════════════════════════════════
# Agent & Phase
# ═══════════════════════════════════════════════════════

@dataclass
class AgentSpec:
    """单个 Agent 的规格定义"""
    id: str
    role: str
    phase: str
    inputs: list[str] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)
    parallel: bool = False
    gate: Optional[str] = None       # gate 条件 (e.g. "CRITICAL — 阻止推进")
    tools: list[str] = field(default_factory=list)
    max_rounds: int = 5
    condition: Optional[str] = None   # 条件执行规则


@dataclass
class Phase:
    """流水线的一个阶段"""
    id: str
    name: str
    agents: list[AgentSpec] = field(default_factory=list)
    hooks: list[str] = field(default_factory=list)     # hook_id 列表，从 hook_manifest 查
    hard_cap: Optional[int] = None                     # token 上限
    blocking: bool = False                             # 是否需要用户确认后才继续
    parallel_group: Optional[list[str]] = None          # 可并行的 agent id 组


# ═══════════════════════════════════════════════════════
# Route Plan
# ═══════════════════════════════════════════════════════

@dataclass
class Intent:
    """意图分类结果"""
    workflow: str
    mode: str
    confidence: str = "medium"          # high / medium / low
    matched_pattern: Optional[str] = None
    reason: Optional[str] = None


@dataclass
class RoutePlan:
    """Router 输出的完整执行计划"""
    workflow: str
    mode: str
    skill: str
    description: str = ""
    phases: list[Phase] = field(default_factory=list)
    estimated_tokens: dict[str, int] = field(default_factory=lambda: {"input": 0, "output": 0})
    mandatory_gates: list[str] = field(default_factory=list)
    generated_at: Optional[str] = None
    intent: Optional[Intent] = None

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, indent=2)

    def phase_count(self) -> int:
        return len(self.phases)

    def agent_count(self) -> int:
        return sum(len(p.agents) for p in self.phases)


# ═══════════════════════════════════════════════════════
# Hook Results
# ═══════════════════════════════════════════════════════

@dataclass
class HookResult:
    """单个 Hook 的执行结果"""
    hook_id: str
    verdict: GateVerdict
    severity: Severity
    detail: str
    evidence: dict[str, Any] = field(default_factory=dict)
    duration_ms: int = 0

    def is_critical_failure(self) -> bool:
        return self.severity == Severity.CRITICAL and self.verdict != GateVerdict.PASS


# ═══════════════════════════════════════════════════════
# Gate
# ═══════════════════════════════════════════════════════

@dataclass
class GateResult:
    """一个 Phase 的综合闸门判定"""
    phase_id: str
    verdict: GateVerdict
    hooks: list[HookResult] = field(default_factory=list)
    critical_failures: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    timestamp: str = ""

    @classmethod
    def from_hook_results(cls, phase_id: str, results: list[HookResult]) -> "GateResult":
        """从 Hook 结果列表自动合成 Gate 判定"""
        criticals = [r.hook_id for r in results if r.is_critical_failure()]
        warns = [r.hook_id for r in results if r.verdict != GateVerdict.PASS and not r.is_critical_failure()]

        if criticals:
            return cls(
                phase_id=phase_id,
                verdict=GateVerdict.FAIL,
                hooks=results,
                critical_failures=criticals,
                warnings=warns,
                timestamp=str(int(time.time()))
            )
        elif warns:
            return cls(
                phase_id=phase_id,
                verdict=GateVerdict.WARN,
                hooks=results,
                warnings=warns,
                timestamp=str(int(time.time()))
            )
        else:
            return cls(
                phase_id=phase_id,
                verdict=GateVerdict.PASS,
                hooks=results,
                timestamp=str(int(time.time()))
            )

    def should_halt(self) -> bool:
        return self.verdict == GateVerdict.FAIL

    def should_warn(self) -> bool:
        return self.verdict == GateVerdict.WARN


# ═══════════════════════════════════════════════════════
# Passport
# ═══════════════════════════════════════════════════════

@dataclass
class PassportEntry:
    """护照中的单条记录"""
    phase_id: str
    completed_at: str
    gate_verdict: str
    hooks: dict[str, str] = field(default_factory=dict)   # hook_id → verdict
    critical_failures: list[str] = field(default_factory=list)
    token_used: int = 0
    hash: str = ""


@dataclass
class Passport:
    """完整的 Material Passport"""
    schema_version: int = 1
    pipeline: str = ""
    created_at: str = ""
    updated_at: str = ""
    phases: dict[str, PassportEntry] = field(default_factory=dict)
    hash_chain: list[dict] = field(default_factory=list)
    token_budget: dict[str, int] = field(default_factory=lambda: {"input": 0, "output": 0})
    token_actual: int = 0

    def latest_hash(self) -> str:
        if not self.hash_chain:
            return "genesis"
        return self.hash_chain[-1].get("hash", "genesis")


# ═══════════════════════════════════════════════════════
# Runtime Events
# ═══════════════════════════════════════════════════════

@dataclass
class RuntimeEvent:
    """Runtime 发出的每一帧事件"""
    type: str                           # spawn_agents / hook_result / gate_result / ask_user / complete
    phase_id: Optional[str] = None
    payload: dict[str, Any] = field(default_factory=dict)


# ═══════════════════════════════════════════════════════
# 工具函数
# ═══════════════════════════════════════════════════════

def compute_entry_hash(phase_id: str, prev_hash: str, verdict: str) -> str:
    """计算单个 Passport entry 的 hash"""
    payload = json.dumps({
        "phase": phase_id,
        "prev": prev_hash,
        "verdict": verdict
    }, sort_keys=True).encode()
    return hashlib.sha256(payload).hexdigest()[:16]


def timestamp_cst() -> str:
    """返回 CST (UTC+8) 时间戳字符串"""
    from datetime import datetime, timezone, timedelta
    return datetime.now(timezone(timedelta(hours=8))).isoformat()
