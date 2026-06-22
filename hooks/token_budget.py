"""
Token Budget Monitor (H6)

监控实际 token 消耗与 plan 预算的偏差。
- 超额 >20%: WARN
- 超额 >50%: FAIL
"""

from hooks.base import BaseHook, HookContext
from core.protocol import HookResult, GateVerdict, Severity


class TokenBudget(BaseHook):
    hook_id = "token_budget"
    severity = Severity.MAJOR

    WARN_THRESHOLD = 0.20
    FAIL_THRESHOLD = 0.50

    def check(self, context: HookContext) -> HookResult:
        # Get budget from plan
        budget = {"input": 0, "output": 0}
        if context.plan:
            budget = context.plan.estimated_tokens

        # Get actual from passport
        actual = 0
        if context.passport and context.passport.token_actual:
            actual = context.passport.token_actual

        budget_total = budget.get("input", 0) + budget.get("output", 0)

        if budget_total == 0:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.PASS,
                severity=self.severity,
                detail="No token budget set — skipping monitor",
                evidence={"budget_total": 0, "actual": actual}
            )

        overshoot = (actual - budget_total) / budget_total if budget_total > 0 else 0

        if overshoot > self.FAIL_THRESHOLD:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.FAIL,
                severity=self.severity,
                detail=f"Token overrun: {actual}/{budget_total} (+{overshoot:.0%}), exceeds {self.FAIL_THRESHOLD:.0%} fail threshold",
                evidence={"budget_total": budget_total, "actual": actual, "overshoot": round(overshoot, 2)}
            )
        elif overshoot > self.WARN_THRESHOLD:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.WARN,
                severity=self.severity,
                detail=f"Token approaching limit: {actual}/{budget_total} (+{overshoot:.0%})",
                evidence={"budget_total": budget_total, "actual": actual, "overshoot": round(overshoot, 2)}
            )

        return HookResult(
            hook_id=self.hook_id,
            verdict=GateVerdict.PASS,
            severity=self.severity,
            detail=f"Token usage OK: {actual}/{budget_total} ({overshoot:+.0%})",
            evidence={"budget_total": budget_total, "actual": actual, "overshoot": round(overshoot, 2)}
        )
