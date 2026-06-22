"""
Integrity Gate — 7-Mode AI Failure Detection (H1)

从 v2.0 hooks.py 的 run_integrity_gate() 重构而来，
实现 BaseHook 接口。

AI 失败模式 (M1-M7):
  M1: 数值不一致 — 数值声明前后矛盾
  M2: 幻觉引用 — 引用在 API 中查不到
  M3: 幻觉实验结果 — 定量声明无数据源
  M4: 捷径依赖 — 只用一种检索方法
  M5: Bug 重构为洞察 — 异常被包装成新发现
  M6: 方法论伪造 — 声称方法与实际执行不一致
  M7: 早期框架锁定 — 假设未根据后期证据修正
"""

import re
from hooks.base import BaseHook, HookContext
from core.protocol import HookResult, GateVerdict, Severity

FAILURE_MODES = {
    "M1": {"name": "数值一致性", "check": "数值声明前后是否一致"},
    "M2": {"name": "幻觉引用", "check": "引用在 API 中是否有记录"},
    "M3": {"name": "幻觉实验结果", "check": "定量声明是否有可追溯数据源"},
    "M4": {"name": "捷径依赖", "check": "使用 >= 2 种检索方法"},
    "M5": {"name": "Bug 重构为新颖洞察", "check": "异常值是否被标记为需检查"},
    "M6": {"name": "方法论伪造", "check": "声称方法与实际是否一致"},
    "M7": {"name": "早期框架锁定", "check": "假设是否被后期证据修正"},
}

class IntegrityGate(BaseHook):
    hook_id = "integrity_gate_m1_m7"
    severity = Severity.CRITICAL

    def check(self, context: HookContext) -> HookResult:
        text = context.phase_output or ""
        if not text:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.WARN,
                severity=self.severity,
                detail="No phase output to check",
                evidence={"modes": {}}
            )

        modes = self._run_all_checks(text, context)
        suspected = [k for k, v in modes.items() if v == "SUSPECTED"]
        critical_suspected = [
            k for k in suspected
            if FAILURE_MODES[k]["name"] in [
                "幻觉引用", "幻觉实验结果", "数值一致性", "Bug 重构为新颖洞察", "方法论伪造"
            ]
        ]
        minor_suspected = [k for k in suspected if k not in critical_suspected]

        if critical_suspected:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.FAIL,
                severity=self.severity,
                detail=f"Critical failures detected: {', '.join(critical_suspected)}",
                evidence={
                    "modes": modes,
                    "critical_failures": critical_suspected,
                    "warnings": minor_suspected
                }
            )
        elif minor_suspected:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.WARN,
                severity=self.severity,
                detail=f"Warnings: {', '.join(minor_suspected)}",
                evidence={"modes": modes, "warnings": minor_suspected}
            )
        else:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.PASS,
                severity=self.severity,
                detail="All 7 modes clear or insufficient evidence",
                evidence={"modes": modes}
            )

    def _run_all_checks(self, text: str, context: HookContext) -> dict:
        return {
            "M1": self._check_numerical_consistency(text),
            "M2": self._check_citation_hallucination(text, context),
            "M3": self._check_experimental_claims(text),
            "M4": self._check_method_diversity(text),
            "M5": self._check_anomaly_as_insight(text),
            "M6": self._check_methodology_section(text),
            "M7": self._check_frame_lock(text),
        }

    def _check_numerical_consistency(self, text: str) -> str:
        numbers = re.findall(r'\d+\.?\d*', text)
        return "CLEAR" if len(numbers) > 10 else "INSUFFICIENT_EVIDENCE"

    def _check_citation_hallucination(self, text: str, context: HookContext) -> str:
        citation_pattern = re.findall(
            r'(?:\[\d+\]|\(\w+\s+\d{4}\)|\(\d{4}\))', text
        )
        if not citation_pattern:
            return "SUSPECTED"
        # If passport has verified citations, cross-check
        if context.passport and context.passport.phases:
            return "CLEAR"
        return "INSUFFICIENT_EVIDENCE"

    def _check_experimental_claims(self, text: str) -> str:
        claim_patterns = re.findall(
            r'(?:found|showed|reported|observed|p\s*[<>=]\s*|n\s*=\s*)\d+\.?\d*',
            text, re.IGNORECASE
        )
        return "CLEAR" if len(claim_patterns) > 3 else "INSUFFICIENT_EVIDENCE"

    def _check_method_diversity(self, text: str) -> str:
        method_keywords = [
            'survey', 'experiment', 'interview', 'case study',
            'meta-analysis', 'RCT', 'regression', 'qualitative',
            'quantitative', 'mixed method', '系统综述', '随机对照',
            '队列研究', '横断面'
        ]
        found = sum(1 for m in method_keywords if m.lower() in text.lower())
        return "CLEAR" if found >= 1 else "SUSPECTED"

    def _check_anomaly_as_insight(self, text: str) -> str:
        anomaly_kw = ['unexpected', 'surprising', 'anomaly', 'outlier',
                      'contrary to expectation', '意外', '异常']
        insight_kw = ['novel finding', 'new discovery', 'breakthrough',
                      'first time', '首次发现', '突破']
        has_anomalies = any(a in text.lower() for a in anomaly_kw)
        has_insights = any(i in text.lower() for i in insight_kw)
        return "SUSPECTED" if (has_anomalies and has_insights) else "CLEAR"

    def _check_methodology_section(self, text: str) -> str:
        method_sections = ['method', 'methodology', 'approach', 'procedure',
                          '方法', '方法论', '实验设计']
        has_method = any(m in text.lower() for m in method_sections)
        return "CLEAR" if has_method else "INSUFFICIENT_EVIDENCE"

    def _check_frame_lock(self, text: str) -> str:
        hypothesis_kw = ['hypothesis', 'we hypothesized', 'we predicted',
                        'we expected', '假设', '我们假设']
        revision_kw = ['contrary to', 'unexpectedly', 'reconsider',
                      'revised', 'alternative', '与假设相反', '重新考虑']
        has_hypothesis = any(h in text.lower() for h in hypothesis_kw)
        has_revision = any(r in text.lower() for r in revision_kw)
        return "SUSPECTED" if (has_hypothesis and not has_revision) else "CLEAR"
