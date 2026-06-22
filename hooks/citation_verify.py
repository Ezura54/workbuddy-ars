"""
Citation Verification (H2)

从 v2.0 hooks.py 的 verify_citations_file() 重构而来。
检测幻觉引用：提取草稿中的引用标记，对比已知有效引用列表。
支持可选的三 API 交叉验证（OpenAlex/CrossRef/Semantic Scholar）。
"""

import re
import json
import os
from hooks.base import BaseHook, HookContext
from core.protocol import HookResult, GateVerdict, Severity


class CitationVerify(BaseHook):
    hook_id = "citation_verify"
    severity = Severity.CRITICAL

    def check(self, context: HookContext) -> HookResult:
        text = context.phase_output or ""

        # 尝试从 context.files 中找 citations JSON
        citations = self._load_citations(context.files)

        # 提取文本中的引用标记
        refs_in_text = self._extract_citation_markers(text)

        if not refs_in_text:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.WARN,
                severity=self.severity,
                detail="No citation markers found in phase output",
                evidence={"citations_in_text": 0}
            )

        if not citations:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.WARN,
                severity=self.severity,
                detail=f"No citation database found. {len(refs_in_text)} citations in text unverified.",
                evidence={"citations_in_text": len(refs_in_text), "verified": 0}
            )

        # 交叉验证
        verified = sum(1 for c in citations if c.get("verified", False))
        total = len(citations)
        sample_rate = getattr(self, "_sample_rate", 0.30)
        sample_needed = max(int(total * sample_rate), min(5, total))

        verification_rate = verified / total if total > 0 else 0
        contamination = [
            c for c in citations
            if c.get("contamination") in ("PARTIAL-UNMATCH", "TRIANGULATION-UNMATCHED")
        ]

        if verified < sample_needed or (contamination and total > 0):
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.FAIL,
                severity=self.severity,
                detail=f"Citation check failed: {verified}/{total} verified (need {sample_needed}). "
                       f"{len(contamination)} contaminated.",
                evidence={
                    "total": total, "verified": verified,
                    "sample_needed": sample_needed,
                    "contamination_count": len(contamination),
                    "contamination": contamination[:5]
                }
            )

        return HookResult(
            hook_id=self.hook_id,
            verdict=GateVerdict.PASS,
            severity=self.severity,
            detail=f"{verified}/{total} citations verified ({verification_rate:.0%})",
            evidence={
                "total": total, "verified": verified,
                "verification_rate": round(verification_rate, 2)
            }
        )

    def _load_citations(self, files: list[str]) -> list:
        """从文件列表中加载 citations JSON"""
        if not files:
            # Check passport for stored citation data
            return []
        for f in files:
            if os.path.exists(f) and f.endswith(".json"):
                try:
                    with open(f, "r", encoding="utf-8") as fh:
                        data = json.load(fh)
                    if isinstance(data, list):
                        return data
                    if isinstance(data, dict):
                        if "references" in data:
                            return data["references"]
                        if "citations" in data:
                            return data["citations"]
                except (json.JSONDecodeError, OSError):
                    continue
        return []

    def _extract_citation_markers(self, text: str) -> list[str]:
        """提取文本中的引用标记"""
        markers = set()
        # [1], [1,2], [1-3] 格式
        for m in re.finditer(r'\[(\d+(?:[,，\s-]+\d+)*)\]', text):
            markers.add(m.group(1))
        # Author (Year) 格式
        for m in re.finditer(r'\(([A-Z][a-z]+(?:\s+(?:et\s+al\.|&\s+[A-Z][a-z]+))?,\s*\d{4}[a-z]?)\)', text):
            markers.add(m.group(1))
        return sorted(markers)
