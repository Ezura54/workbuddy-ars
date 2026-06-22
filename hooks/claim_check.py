"""
Claim-Audit (H4)

合并 v2.0 的:
  - claim_audit_pipeline.py
  - claim_audit_finalizer.py
  - claim_audit_calibration.py
  - uncited_assertion_detector.py
  - check_claim_audit_consistency.py

检测:
  1. 未被引用的定量声明 (uncited assertions)
  2. 断言强度与引用质量不匹配
  3. 统计声明缺少 p 值或效应量
"""

import re
from hooks.base import BaseHook, HookContext
from core.protocol import HookResult, GateVerdict, Severity


class ClaimCheck(BaseHook):
    hook_id = "claim_check"
    severity = Severity.MAJOR

    def check(self, context: HookContext) -> HookResult:
        text = context.phase_output or ""
        if not text:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.PASS,
                severity=self.severity,
                detail="No phase output — skipping claim audit",
                evidence={}
            )

        issues = []

        # Check 1: 未引用断言
        uncited = self._detect_uncited_assertions(text)
        if uncited > 2:
            issues.append(f"{uncited} uncited assertions detected (threshold: 2)")

        # Check 2: 强断言弱引用
        strong_claims = self._detect_strong_claims_weak_citations(text)
        if strong_claims:
            issues.append(f"{len(strong_claims)} strong claim(s) with weak/missing citation")

        # Check 3: 统计声明不完整
        stat_issues = self._check_statistical_completeness(text)
        if stat_issues:
            issues.append(stat_issues)

        if not issues:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.PASS,
                severity=self.severity,
                detail="All claims properly cited and supported",
                evidence={"uncited_assertions": uncited}
            )

        if uncited > 10:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.FAIL,
                severity=self.severity,
                detail="; ".join(issues),
                evidence={"issues": issues, "uncited_count": uncited}
            )

        return HookResult(
            hook_id=self.hook_id,
            verdict=GateVerdict.WARN,
            severity=self.severity,
            detail="; ".join(issues),
            evidence={"issues": issues}
        )

    def _detect_uncited_assertions(self, text: str) -> int:
        """检测未被引用的定量声明"""
        # 找出所有包含数字的句子
        sentences = re.split(r'(?<=[.!?。！？])\s+', text)
        uncited = 0
        strong_patterns = [
            r'\d+% increase', r'\d+% decrease', r'\d+% reduction',
            r'\d+倍', r'\d+% of', r'significant\w* (?:increase|decrease|difference)',
            r'p\s*[<>=]\s*0\.\d+', r'n\s*=\s*\d+',
            r'OR\s*=\s*[\d.]+', r'RR\s*=\s*[\d.]+', r'HR\s*=\s*[\d.]+',
            r'CI\s*[\[\(][\d.,\s]+[\]\)]', r'显著', r'明显改善',
            r'reduc\w*\s+.*\d+%', r'cure\s+rate', r'mortality.*\d+%',
            r'paradigm\s+shift', r'breakthrough', r'never.*achieved',
            r'exceeds\s+\d+%', r'超过.*\d+%',
        ]
        for sent in sentences:
            if any(re.search(p, sent, re.IGNORECASE) for p in strong_patterns):
                # Check if sentence has a citation marker
                has_citation = bool(re.search(r'[\[\(]\d+[\]\)]|et\s+al|\[\d', sent))
                if not has_citation:
                    uncited += 1
        return uncited

    def _detect_strong_claims_weak_citations(self, text: str) -> list:
        """检测强断言 + 弱引用的组合"""
        strong_kw = [
            'proves', 'proven', 'demonstrates conclusively',
            'establishes', 'definitively', '证明', '证实', '确定',
            'reduces mortality', 'cure rate', 'cures', 'paradigm shift',
            'never achieved', 'exceeds', '超过',
        ]
        issues = []
        sentences = re.split(r'(?<=[.!?。！？])\s+', text)
        for sent in sentences:
            if any(kw in sent.lower() for kw in strong_kw):
                has_citation = bool(re.search(r'[\[\(]\d+[\]\)]|et\s+al', sent))
                if not has_citation:
                    issues.append(sent[:100] + "...")
        return issues[:5]

    def _check_statistical_completeness(self, text: str) -> str | None:
        """检查统计声明是否完整（有无 p 值/效应量/CI）"""
        # 找 "significant" 但缺少 p 值或 CI 的声明
        sig_pattern = re.compile(
            r'significant\w*\s+(?:difference|effect|correlation|association|increase|decrease)',
            re.IGNORECASE
        )
        incomplete = 0
        for m in sig_pattern.finditer(text):
            # 检查前后 200 字符是否有 p 值或 CI
            context_window = text[max(0, m.start()-200):m.end()+200]
            has_p_value = bool(re.search(r'p\s*[<>=]\s*0\.\d+', context_window))
            has_ci = bool(re.search(r'CI\s*[\[\(]|confidence\s*interval', context_window, re.IGNORECASE))
            if not (has_p_value or has_ci):
                incomplete += 1

        if incomplete > 2:
            return f"{incomplete} 'significant' claim(s) without p-value or CI"
        return None
