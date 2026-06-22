"""
Passport Manager — 从 v2.0 hooks.py 抽离的独立模块

职责:
  1. 创建 passport（从 RoutePlan 初始化）
  2. 记录每个 phase 的 gate 结果
  3. 维护 hash 链（防篡改审计）
  4. 更新 token 消耗
  5. Schema 版本迁移
"""

import json
import os
import hashlib
from typing import Optional
from core.protocol import (
    RoutePlan, GateResult, Passport, PassportEntry, HookResult,
    compute_entry_hash, timestamp_cst
)


class PassportManager:
    """Material Passport 的完整生命周期管理"""

    SCHEMA_VERSION = 2   # v3.0 重新开始计数

    def __init__(self, passport_path: str):
        self.path = passport_path
        self.passport: Optional[Passport] = None
        self._load_or_create()

    def _load_or_create(self):
        """加载已有 passport 或创建空白实例"""
        if os.path.exists(self.path):
            with open(self.path, "r", encoding="utf-8") as f:
                raw = json.load(f)

            # Reconstruct PassportEntry from raw dicts
            phases = {}
            for pid, pdata in raw.get("phases", {}).items():
                if isinstance(pdata, dict):
                    phases[pid] = PassportEntry(**{
                        k: v for k, v in pdata.items()
                        if k in PassportEntry.__dataclass_fields__
                    })
                else:
                    phases[pid] = pdata

            # Build Passport from filtered fields
            passport_fields = {}
            for k in Passport.__dataclass_fields__:
                if k in raw:
                    passport_fields[k] = raw[k]
            passport_fields["phases"] = phases
            passport_fields.setdefault("schema_version", self.SCHEMA_VERSION)

            self.passport = Passport(**passport_fields)

            # Schema 版本迁移
            if self.passport.schema_version < self.SCHEMA_VERSION:
                self._migrate()
        else:
            self.passport = Passport(schema_version=self.SCHEMA_VERSION)

    # ─── Create ───
    def create(self, plan: RoutePlan):
        """从 RoutePlan 初始化 passport"""
        self.passport = Passport(
            schema_version=self.SCHEMA_VERSION,
            pipeline=f"{plan.workflow}:{plan.mode}",
            created_at=timestamp_cst(),
            token_budget=plan.estimated_tokens,
            token_actual=0,
            phases={},
            hash_chain=[]
        )
        self._save()

    def create_empty(self):
        """创建空白 passport（无需 RoutePlan）"""
        self.passport = Passport(
            schema_version=self.SCHEMA_VERSION,
            created_at=timestamp_cst(),
            phases={},
            hash_chain=[]
        )
        self._save()

    # ─── Record ───
    def record(self, phase_id: str, gate: GateResult, hook_results: list[HookResult],
               token_used: int = 0):
        """记录一个 phase 的完成状态"""
        prev_hash = self.passport.latest_hash()
        entry_hash = compute_entry_hash(phase_id, prev_hash, gate.verdict.value)

        entry = PassportEntry(
            phase_id=phase_id,
            completed_at=timestamp_cst(),
            gate_verdict=gate.verdict.value,
            hooks={h.hook_id: h.verdict.value for h in hook_results},
            critical_failures=gate.critical_failures,
            token_used=token_used,
            hash=entry_hash
        )

        self.passport.phases[phase_id] = entry
        self.passport.hash_chain.append({
            "phase": phase_id,
            "hash": entry_hash,
            "prev": prev_hash
        })
        self.passport.token_actual += token_used
        self._save()

    # ─── Verify ───
    def verify_chain(self) -> bool:
        """验证 hash 链完整性"""
        prev = "genesis"
        for entry in self.passport.hash_chain:
            computed = compute_entry_hash(
                entry["phase"], prev,
                self.passport.phases.get(entry["phase"], 
                    PassportEntry(phase_id="", completed_at="", gate_verdict="")).gate_verdict
            )
            if computed != entry["hash"]:
                return False
            prev = entry["hash"]
        return True

    def summary(self) -> dict:
        """返回 passport 摘要"""
        if not self.passport:
            return {"status": "empty"}
        return {
            "pipeline": self.passport.pipeline,
            "phases_completed": len(self.passport.phases),
            "hash_chain_length": len(self.passport.hash_chain),
            "chain_verified": self.verify_chain(),
            "token_budget": self.passport.token_budget,
            "token_actual": self.passport.token_actual,
            "last_phase": self.passport.hash_chain[-1]["phase"] if self.passport.hash_chain else None,
            "gates": {
                pid: e.gate_verdict
                for pid, e in self.passport.phases.items()
            }
        }

    # ─── Internal ───
    def _save(self):
        """原子写入 passport 文件"""
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self._to_dict(), f, indent=2, ensure_ascii=False)
        os.replace(tmp, self.path)

    def _to_dict(self) -> dict:
        d = {
            "schema_version": self.passport.schema_version,
            "pipeline": self.passport.pipeline,
            "created_at": self.passport.created_at,
            "updated_at": timestamp_cst(),
            "phases": {
                pid: {
                    "phase_id": pid,
                    "completed_at": e.completed_at,
                    "gate_verdict": e.gate_verdict,
                    "hooks": e.hooks,
                    "critical_failures": e.critical_failures,
                    "token_used": e.token_used,
                    "hash": e.hash,
                }
                for pid, e in self.passport.phases.items()
            },
            "hash_chain": self.passport.hash_chain,
            "token_budget": self.passport.token_budget,
            "token_actual": self.passport.token_actual,
        }
        return d

    def _migrate(self):
        """Schema 版本迁移"""
        current = self.passport.schema_version
        if current < 2:
            # v1→v2: 重命名字段等
            pass
        self.passport.schema_version = self.SCHEMA_VERSION
        self._save()
