"""
Router / intent classification tests.

Coverage:
- 10+ English triggers (ars-plan, ars-full, etc.)
- 15+ Chinese triggers (写论文, 审稿, 帮我厘清, etc.)
- Codex aliases
- Fallback behavior
- Confidence levels
"""

import pytest
from router.classifier import Router


class TestCodexAliases:
    """Test Codex-style exact aliases (highest priority)."""

    @pytest.mark.parametrize("input_text, expected_workflow, expected_mode", [
        ("ars-plan", "academic-paper", "plan"),
        ("ars-outline", "academic-paper", "outline-only"),
        ("ars-full", "academic-pipeline", "full"),
        ("ars-reviewer", "academic-paper-reviewer", "full"),
        ("ars-lit-review", "academic-paper", "lit-review"),
        ("ars-citation-check", "academic-paper", "citation-check"),
        ("ars-format-convert", "academic-paper", "format-convert"),
        ("ars-revision", "academic-paper", "revision"),
        ("ars-revision-coach", "academic-paper", "revision-coach"),
        ("ars-abstract", "academic-paper", "abstract-only"),
        ("ars-disclosure", "academic-paper", "disclosure"),
    ])
    def test_codex_aliases(self, router, input_text, expected_workflow, expected_mode):
        plan = router.route(input_text)
        assert plan.workflow == expected_workflow, f"Input: {input_text}"
        assert plan.mode == expected_mode, f"Input: {input_text}"
        assert plan.intent.confidence in ("high", "medium")


class TestChineseTriggers:
    """Test Chinese natural language triggers."""

    @pytest.mark.parametrize("input_text, expected_workflow, expected_mode", [
        # Writing
        ("帮我写一篇论文", "academic-paper", "full"),
        ("写一篇关于AI在药学中应用的论文", "academic-paper", "full"),
        ("我想写一篇学术论文", "academic-paper", "full"),
        ("写论文", "academic-paper", "full"),
        # Review
        ("审稿这篇论文", "academic-paper-reviewer", "full"),
        ("帮我审查这篇论文", "academic-paper-reviewer", "full"),
        ("同行评审一下", "academic-paper-reviewer", "full"),
        ("再审这篇", "academic-paper-reviewer", "re-review"),
        ("快速审稿这篇", "academic-paper-reviewer", "quick"),
        ("检查论文方法论", "academic-paper-reviewer", "methodology-focus"),
        # Research
        ("帮我厘清研究方向", "deep-research", "socratic"),
        ("帮我做系统综述", "deep-research", "systematic-review"),
        ("快速了解这个领域", "deep-research", "quick"),
        ("事实核查一下", "deep-research", "fact-check"),
        ("进行学术研究", "deep-research", "full"),
        # Pipeline
        ("完整流程写一篇论文", "academic-pipeline", "full"),
        ("端到端研究", "academic-pipeline", "full"),
        ("从研究到论文全流程", "academic-pipeline", "full"),
        # Paper sub-modes
        ("帮我规划论文", "academic-paper", "plan"),
        ("写一篇论文大纲", "academic-paper", "outline-only"),
        ("写摘要", "academic-paper", "abstract-only"),
        ("修改论文", "academic-paper", "revision"),
        ("检查引用格式", "academic-paper", "citation-check"),
        ("转LaTeX格式", "academic-paper", "format-convert"),
        # Experiment
        ("运行实验分析数据", "experiment-agent", "run"),
        ("设计一个实验", "experiment-agent", "plan"),
    ])
    def test_chinese_triggers(self, router, input_text, expected_workflow, expected_mode):
        plan = router.route(input_text)
        assert plan.workflow == expected_workflow, (
            f"Input: '{input_text}' → expected {expected_workflow}:{expected_mode}, "
            f"got {plan.workflow}:{plan.mode}"
        )
        assert plan.mode == expected_mode, (
            f"Input: '{input_text}' → expected {expected_workflow}:{expected_mode}, "
            f"got {plan.workflow}:{plan.mode}"
        )


class TestEnglishTriggers:
    """Test English language triggers."""

    @pytest.mark.parametrize("input_text, expected_workflow, expected_mode", [
        ("write a paper about AI", "academic-paper", "full"),
        ("review this paper", "academic-paper-reviewer", "full"),
        ("systematic review of depression treatments", "deep-research", "systematic-review"),
        ("guide my research", "deep-research", "socratic"),
        ("end to end research pipeline", "academic-pipeline", "full"),
        ("fact check these claims", "deep-research", "fact-check"),
        ("run experiment analysis", "experiment-agent", "run"),
        ("design experiment", "experiment-agent", "plan"),
    ])
    def test_english_triggers(self, router, input_text, expected_workflow, expected_mode):
        plan = router.route(input_text)
        assert plan.workflow == expected_workflow, f"Input: {input_text}"
        assert plan.mode == expected_mode, f"Input: {input_text}"


class TestEdgeCases:
    """Test edge cases and fallback behavior."""

    def test_empty_input(self, router):
        plan = router.route("")
        assert plan.workflow == "deep-research"
        assert plan.mode == "socratic"
        assert plan.intent.confidence == "low"

    def test_gibberish_input(self, router):
        plan = router.route("asdfghjkl")
        assert plan.workflow == "deep-research"
        assert plan.mode == "socratic"
        assert plan.intent.confidence == "low"

    def test_skill_attribute(self, router):
        plan = router.route("写一篇论文")
        assert plan.skill == "academic-paper-writer"

        plan2 = router.route("审稿这篇论文")
        assert plan2.skill == "academic-paper-reviewer"

    def test_intent_metadata(self, router):
        plan = router.route("ars-full")
        assert plan.intent is not None
        assert plan.intent.confidence == "high"
        assert plan.intent.matched_pattern is not None

    def test_pipeline_has_estimated_tokens(self, router):
        plan = router.route("ars-full")
        assert plan.estimated_tokens is not None
        assert isinstance(plan.estimated_tokens, dict)

    def test_route_rules_loaded(self, router):
        """Verify route_rules.yaml was loaded."""
        assert len(router.route_rules) > 30, f"Expected >30 rules, got {len(router.route_rules)}"
        assert any(r.get("patterns") for r in router.route_rules)


class TestAcademicResearchSuite:
    """Test $academic-research-suite prefixed triggers."""

    @pytest.mark.parametrize("input_text, expected_workflow", [
        ("$academic-research-suite full pipeline", "academic-pipeline"),
        ("academic-research-suite review paper", "academic-paper-reviewer"),
        ("academic-research-suite write paper", "academic-paper"),
        ("academic-research-suite guide me", "deep-research"),
        ("academic-research-suite research topic", "deep-research"),
    ])
    def test_prefix_triggers(self, router, input_text, expected_workflow):
        plan = router.route(input_text)
        assert plan.workflow == expected_workflow, f"Input: {input_text}"
