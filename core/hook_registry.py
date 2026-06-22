"""
Hook Registry — 统一的 Hook 加载与调度

从 hook_manifest.yaml 读取注册清单，按 phase 匹配触发，
依次执行所有匹配的 hooks，汇总 GateResult。

替代 v2.0 的 50+ 散落 check 脚本的手动运行。
"""

import yaml
import importlib
import os
from typing import Optional, Any
from hooks.base import BaseHook, HookContext
from core.protocol import HookResult, GateResult, RoutePlan, Passport


class HookRegistry:
    """Hook 注册中心：加载 manifest → 匹配 phase → 执行 → 汇总"""

    def __init__(self, manifest_path: Optional[str] = None):
        if manifest_path is None:
            manifest_path = os.path.join(
                os.path.dirname(__file__), "..", "hooks", "hook_manifest.yaml"
            )
        self.manifest_path = os.path.abspath(manifest_path)
        self.manifest: dict = {}
        self._loaded_hooks: dict[str, BaseHook] = {}
        self._load_manifest()

    def _load_manifest(self):
        """解析 hook_manifest.yaml"""
        with open(self.manifest_path, "r", encoding="utf-8") as f:
            self.manifest = yaml.safe_load(f) or {}

    def get_hook(self, hook_id: str) -> Optional[BaseHook]:
        """按需加载单个 hook 实例"""
        if hook_id in self._loaded_hooks:
            return self._loaded_hooks[hook_id]

        for hook_def in self.manifest.get("hooks", []):
            if hook_def["id"] == hook_id:
                return self._instantiate(hook_def)
        return None

    def get_hooks_for_phase(self, phase_id: str, trigger: str = "post_phase") -> list[BaseHook]:
        """获取某个 phase + 触发时机对应的所有 hook 实例"""
        matched = []
        for hook_def in self.manifest.get("hooks", []):
            if hook_def.get("trigger") != trigger:
                continue
            phases = hook_def.get("trigger_phases", [])
            if "*" in phases or phase_id in phases:
                hook = self._instantiate(hook_def)
                if hook:
                    matched.append(hook)
        return matched

    def run_for_phase(self, phase_id: str, phase_output: str,
                      passport: Optional[Passport] = None,
                      plan: Optional[RoutePlan] = None,
                      files: list[str] = None,
                      metadata: dict[str, Any] = None,
                      trigger: str = "post_phase") -> list[HookResult]:
        """执行某个 phase 的所有匹配 hooks"""
        hooks = self.get_hooks_for_phase(phase_id, trigger)
        if not hooks:
            return []

        context = HookContext(
            phase_id=phase_id,
            phase_output=phase_output,
            passport=passport,
            plan=plan,
            files=files or [],
            metadata=metadata or {}
        )

        results = []
        for hook in hooks:
            result = hook.run(context)
            results.append(result)
        return results

    def _instantiate(self, hook_def: dict) -> Optional[BaseHook]:
        """动态加载 hook 类并实例化"""
        hook_id = hook_def["id"]
        if hook_id in self._loaded_hooks:
            return self._loaded_hooks[hook_id]

        try:
            module = importlib.import_module(hook_def["module"])
            cls = getattr(module, hook_def["class"])
            instance = cls()
            # 注入 config
            if "config" in hook_def:
                for key, val in hook_def["config"].items():
                    setattr(instance, f"_{key}", val)
            self._loaded_hooks[hook_id] = instance
            return instance
        except (ImportError, AttributeError) as e:
            print(f"[HookRegistry] Failed to load {hook_def['id']}: {e}")
            return None

    def list_hooks(self) -> list[dict]:
        """列出所有注册的 hooks（摘要）"""
        return [
            {
                "id": h["id"],
                "severity": h.get("severity", "N/A"),
                "trigger_phases": h.get("trigger_phases", []),
                "description": h.get("description", "")[:80]
            }
            for h in self.manifest.get("hooks", [])
        ]
