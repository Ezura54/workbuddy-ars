"""
Temporal Integrity Audit (H3)

合并 v2.0 的 check_v3_8_annotation_literal_sync.py, check_v3_9_0_triangulation.py,
check_cross_model_verification_sync.py 等时间一致性相关检查。

检测:
  1. "未来引用" — 引用日期晚于当前日期
  2. 时间错位 — 数据来源时间与文章时间线矛盾
  3. 版本不一致 — 同一引用出现不同年份
"""

import re
from datetime import datetime
from hooks.base import BaseHook, HookContext
from core.protocol import HookResult, GateVerdict, Severity


class TemporalAudit(BaseHook):
    hook_id = "temporal_audit"
    severity = Severity.MAJOR

    FUTURE_THRESHOLD_DAYS = 30  # 允许发表日期在 30 天内的"未来"（预印本）

    def check(self, context: HookContext) -> HookResult:
        text = context.phase_output or ""
        if not text:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.PASS,
                severity=self.severity,
                detail="No phase output — skipping temporal audit",
                evidence={}
            )

        issues = []

        # Check 1: 未来引用
        future_refs = self._detect_future_citations(text)
        if future_refs:
            issues.append(f"{len(future_refs)} future citation(s) detected: {future_refs[:3]}")

        # Check 2: 年份矛盾 — 同一作者在不同位置出现不同年份
        year_inconsistencies = self._detect_year_inconsistencies(text)
        if year_inconsistencies:
            issues.append(f"{len(year_inconsistencies)} year inconsistency(s)")

        # Check 3: 时间线逻辑 — "近年"引用超过 5 年
        timeline_issues = self._check_timeline_logic(text)
        if timeline_issues:
            issues.append(timeline_issues)

        if not issues:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.PASS,
                severity=self.severity,
                detail="Temporal audit passed",
                evidence={"issues": []}
            )

        return HookResult(
            hook_id=self.hook_id,
            verdict=GateVerdict.WARN,
            severity=self.severity,
            detail="; ".join(issues),
            evidence={"issues": issues}
        )

    def _detect_future_citations(self, text: str) -> list:
        """检测超出当前年份的引用"""
        current_year = datetime.now().year
        future_refs = []
        # 匹配 (Author, 20XX) 格式
        for m in re.finditer(r'\([^)]*?(20\d{2})[^)]*?\)', text):
            year = int(m.group(1))
            if year > current_year:
                future_refs.append(str(year))
        return list(set(future_refs))

    def _detect_year_inconsistencies(self, text: str) -> list:
        """检测同一作者出现不同年份的引用"""
        author_year = re.findall(
            r'([A-Z][a-z]+(?:\s+(?:et\s+al\.|&\s+[A-Z][a-z]+))?),?\s*(20\d{2})', text
        )
        seen = {}
        inconsistencies = []
        for author, year in author_year:
            if author in seen and seen[author] != year:
                inconsistencies.append(f"{author}: {seen[author]} vs {year}")
            seen[author] = year
        return inconsistencies

    def _check_timeline_logic(self, text: str) -> str | None:
        """检查时间线逻辑 — '近年'/'recent' 引用如果超过 5 年则告警"""
        current_year = datetime.now().year
        recent_kw = ['近年', 'recent', 'recently', '最新']
        if any(kw in text.lower() for kw in recent_kw):
            years = [int(y) for y in re.findall(r'(20\d{2})', text) if int(y) < current_year]
            if years and max(years) < current_year - 5:
                return f"'Recent' references include years from {min(years)}-{max(years)} " \
                       f"(oldest: {current_year - max(years)} years ago)"
        return None
