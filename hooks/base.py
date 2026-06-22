"""
BaseHook — 所有 Hook 的统一接口

每个 Hook 实现 check() 方法：
- 输入: HookContext (phase output, passport state, plan, files)
- 输出: HookResult (verdict, severity, detail, evidence)
"""

import time
from typing import Any
from dataclasses import dataclass
from core.protocol import HookResult, GateVerdict, Severity, RoutePlan, Passport


@dataclass
class HookContext:
    """Hook 执行上下文"""
    phase_id: str
    phase_output: str = ""              # Agent 输出的文本
    passport: Passport | None = None    # 当前 Passport 状态
    plan: RoutePlan | None = None       # 完整的 RoutePlan
    files: list[str] = None             # 相关文件路径
    metadata: dict[str, Any] = None     # 额外元数据

    def __post_init__(self):
        if self.files is None:
            self.files = []
        if self.metadata is None:
            self.metadata = {}


class BaseHook:
    """
    Hook 基类。子类只需实现 check() 方法。

    属性:
        hook_id: 唯一标识符（与 hook_manifest.yaml 中的 id 对应）
        severity: 默认严重级别
        trigger: 触发时机（pre_phase / post_phase / on_gate_fail）
    """

    hook_id: str = "base"
    severity: Severity = Severity.MAJOR
    trigger: str = "post_phase"

    def check(self, context: HookContext) -> HookResult:
        """
        执行检测。子类必须实现此方法。

        返回:
            HookResult — 包含 verdict, detail, evidence
        """
        raise NotImplementedError(f"{self.__class__.__name__}.check() not implemented")

    def run(self, context: HookContext) -> HookResult:
        """带耗时统计的执行包装器"""
        t0 = time.time()
        try:
            result = self.check(context)
        except Exception as e:
            result = HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.WARN,
                severity=self.severity,
                detail=f"Hook execution error: {e}",
                evidence={"error": str(e)}
            )
        result.duration_ms = int((time.time() - t0) * 1000)
        return result
