"""
Reproducibility Lock (H5)

从 v2.0 check_repro_lock.py 重构。
检查最终输出是否记录足够信息以确保独立复现。

检测:
  1. 数据源是否记录
  2. 分析脚本路径是否记录
  3. 软件版本是否记录
  4. 随机种子是否固定
"""

import re
from hooks.base import BaseHook, HookContext
from core.protocol import HookResult, GateVerdict, Severity


class ReproLock(BaseHook):
    hook_id = "repro_lock"
    severity = Severity.MAJOR

    REQUIRED_FIELDS = ["data_source", "script_path", "software_version"]

    def check(self, context: HookContext) -> HookResult:
        text = context.phase_output or ""
        if not text:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.WARN,
                severity=self.severity,
                detail="No phase output — cannot verify reproducibility",
                evidence={}
            )

        checks = {
            "data_source": self._check_data_source(text),
            "script_path": self._check_script_path(text, context),
            "software_version": self._check_software_version(text),
            "random_seed": self._check_random_seed(text),
        }

        missing = [k for k, v in checks.items() if not v and k in self.REQUIRED_FIELDS]
        partial = [k for k, v in checks.items() if not v and k not in self.REQUIRED_FIELDS]

        if missing:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.WARN,
                severity=self.severity,
                detail=f"Missing reproducibility info: {', '.join(missing)}",
                evidence={"checks": checks, "missing": missing}
            )

        if partial:
            return HookResult(
                hook_id=self.hook_id,
                verdict=GateVerdict.PASS,
                severity=self.severity,
                detail=f"Reproducibility lock passed (optional missing: {', '.join(partial)})",
                evidence={"checks": checks}
            )

        return HookResult(
            hook_id=self.hook_id,
            verdict=GateVerdict.PASS,
            severity=self.severity,
            detail="All reproducibility requirements met",
            evidence={"checks": checks}
        )

    def _check_data_source(self, text: str) -> bool:
        patterns = [
            r'data\s+(?:source|available|from|obtained)',
            r'数据(?:来源|来自|获取)',
            r'(?:dataset|repository|archive)',
            r'(?:https?://|doi:|DOI\s)',
        ]
        return any(re.search(p, text, re.IGNORECASE) for p in patterns)

    def _check_script_path(self, text: str, context: HookContext) -> bool:
        # Check if .py / .R files are referenced
        if re.search(r'\.py\b|\.R\b|\.ipynb\b|script', text):
            return True
        # Check if context files include scripts
        if context.files:
            return any(
                f.endswith(('.py', '.R', '.ipynb', '.sh'))
                for f in context.files
            )
        return False

    def _check_software_version(self, text: str) -> bool:
        patterns = [
            r'(?:python|r|spss|sas|stata|matlab)\s+\d+\.\d+',
            r'(?:version|Version|版本)\s+\d+\.\d+',
            r'package\s+\w+\s+(?:v|version)\s*\d+\.\d+',
            r'library\(', r'require\(', r'import\s+\w+',
        ]
        return any(re.search(p, text, re.IGNORECASE) for p in patterns)

    def _check_random_seed(self, text: str) -> bool:
        patterns = [
            r'(?:random.seed|set\.seed|random_state|seed)\s*[=(]\s*\d+',
            r'(?:随机种子|固定随机)',
            r'reproducible',
        ]
        return any(re.search(p, text, re.IGNORECASE) for p in patterns)
