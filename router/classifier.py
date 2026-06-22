"""
Router — 意图分类器 (v3.0)

从 v2.0 planner.py 重构：
  - 路由规则从 Python 代码分离到 route_rules.yaml
  - 纯化匹配逻辑，不包含 workflow/mode 定义（那些移到 agents/teams.yaml）
  - 输出 RoutePlan dataclass 而非裸字典
"""

import re
import yaml
import os
from typing import Optional
from core.protocol import RoutePlan, Intent


class Router:
    """
    意图分类 + Plan 生成。

    用法:
        router = Router()
        plan = router.route("帮我写一篇关于AI在药学中应用的论文")
        # plan.workflow → "academic-paper"
        # plan.mode → "full"
    """

    def __init__(self, rules_path: Optional[str] = None):
        if rules_path is None:
            rules_path = os.path.join(os.path.dirname(__file__), "route_rules.yaml")
        self.rules_path = os.path.abspath(rules_path)
        self.rules: list[dict] = []
        self.route_rules: list[dict] = []  # alias for backward compat
        self._load_rules()

    def _load_rules(self):
        """加载规则文件"""
        with open(self.rules_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        self.rules = data.get("rules", [])
        self.route_rules = self.rules  # sync alias

    def classify(self, user_input: str) -> Intent:
        """
        意图分类。按规则列表从上到下匹配，先匹配先返回。
        """
        text = user_input.strip()

        for rule in self.rules:
            for pattern in rule.get("patterns", []):
                try:
                    if re.search(pattern, text, re.IGNORECASE):
                        return Intent(
                            workflow=rule["workflow"],
                            mode=rule.get("mode", "full"),
                            confidence=rule.get("confidence", "medium"),
                            matched_pattern=pattern
                        )
                except re.error:
                    continue

        # Fallback: Socratic deep research（最安全默认）
        return Intent(
            workflow="deep-research",
            mode="socratic",
            confidence="low",
            reason="ambiguous_intent_defaults_to_socratic"
        )

    def route(self, user_input: str) -> RoutePlan:
        """
        完整的路由：intent → RoutePlan
        """
        intent = self.classify(user_input)
        return RoutePlan(
            workflow=intent.workflow,
            mode=intent.mode,
            skill=self._workflow_to_skill(intent.workflow),
            description=f"Routed via: {intent.matched_pattern or 'fallback'}",
            intent=intent
        )

    @staticmethod
    def _workflow_to_skill(workflow: str) -> str:
        """workflow 名 → skill 名映射"""
        mapping = {
            "deep-research": "academic-deep-research",
            "academic-paper": "academic-paper-writer",
            "academic-paper-reviewer": "academic-paper-reviewer",
            "academic-pipeline": "academic-pipeline",
            "experiment-agent": "experiment-agent",
        }
        return mapping.get(workflow, workflow)

    def list_rules(self) -> list[dict]:
        """列出所有规则摘要"""
        return [
            {"id": r["id"], "workflow": r["workflow"], "mode": r.get("mode", "full")}
            for r in self.rules
        ]
