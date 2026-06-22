"""
Hook System — 统一的质量检测插件协议

v3.0 将所有 v2.0 的 50+ check 脚本统一为 6 个标准 Hook，
每个 Hook 实现 BaseHook 接口，通过 hook_manifest.yaml 注册。
"""

from .base import BaseHook, HookContext
from .integrity_gate import IntegrityGate
from .citation_verify import CitationVerify
from .temporal_audit import TemporalAudit
from .claim_check import ClaimCheck
from .repro_lock import ReproLock
from .token_budget import TokenBudget

__all__ = [
    "BaseHook", "HookContext",
    "IntegrityGate", "CitationVerify", "TemporalAudit",
    "ClaimCheck", "ReproLock", "TokenBudget",
]
