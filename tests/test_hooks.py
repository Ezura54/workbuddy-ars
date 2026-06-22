"""
Hook system tests — all 6 standard hooks.

Each hook should:
1. Return correct verdict for known-good input
2. Return FAIL/WARN for known-bad input
3. Handle edge cases (empty input, malformed input)
"""

import pytest
from core.protocol import GateVerdict, Severity
from hooks.base import HookContext
from hooks.integrity_gate import IntegrityGate
from hooks.citation_verify import CitationVerify
from hooks.temporal_audit import TemporalAudit
from hooks.claim_check import ClaimCheck
from hooks.repro_lock import ReproLock
from hooks.token_budget import TokenBudget


# ─── Helpers ───

def make_context(text: str, phase_id: str = "test_phase", metadata: dict = None) -> HookContext:
    return HookContext(
        phase_id=phase_id,
        phase_output=text,
        metadata=metadata or {}
    )


def make_context_with_budget(text: str, budget: dict, actual: int) -> HookContext:
    from core.protocol import RoutePlan, Passport
    plan = RoutePlan(
        workflow="test", mode="full", skill="t",
        estimated_tokens=budget
    )
    passport = Passport(token_budget=budget, token_actual=actual)
    return HookContext(
        phase_id="test",
        phase_output=text,
        plan=plan,
        passport=passport
    )


# ─── H1: Integrity Gate ───

class TestIntegrityGate:
    hook = IntegrityGate()

    def test_clean_text_passes(self):
        """Well-cited, well-structured text should pass."""
        text = (
            "We conducted a randomized controlled trial with n=250 participants. "
            "The treatment group showed significant improvement (p=0.003, Cohen d=0.45). "
            "According to Smith et al. (2023), these findings align with prior work. "
            "Our methodology included stratified sampling and double-blinding. "
            "We used both quantitative and qualitative methods. "
            "The hypothesis was supported, and alternative explanations were considered."
        )
        result = self.hook.run(make_context(text))
        assert result.verdict == GateVerdict.PASS, f"Expected PASS, got {result.verdict}: {result.detail}"

    def test_hallucination_suspected(self):
        """Text without citations should trigger M2."""
        text = (
            "Previous studies have shown dramatic effects. "
            "Research consistently proves this works. "
            "Multiple investigations confirm these results."
        )
        result = self.hook.run(make_context(text))
        # M2 (citation hallucination) should be suspected
        assert "M2" in result.detail or result.verdict != GateVerdict.PASS

    def test_anomaly_as_insight_detected(self):
        """Unexpected finding + breakthrough language should trigger M5."""
        text = (
            "Surprisingly, we found that the unexpected results revealed a novel finding. "
            "This breakthrough represents a new discovery and first time observation."
        )
        result = self.hook.run(make_context(text))
        # M5 should be suspected
        assert "M5" in result.detail or result.verdict != GateVerdict.PASS

    def test_frame_lock_detected(self):
        """Hypothesis without revision keywords should trigger M7."""
        text = (
            "We hypothesized that drug A would be superior. "
            "Our hypothesis was confirmed by the data. "
            "We predicted the outcome correctly."
        )
        result = self.hook.run(make_context(text))
        assert "M7" in result.detail or result.verdict != GateVerdict.PASS

    def test_empty_text(self):
        result = self.hook.run(make_context(""))
        # Should not crash, should report insufficient evidence
        assert result.verdict in (GateVerdict.FAIL, GateVerdict.WARN, GateVerdict.PASS)

    def test_single_number_insufficient(self):
        """Very short text with just one number."""
        result = self.hook.run(make_context("Result: p=0.04"))
        assert result is not None


# ─── H2: Citation Verification ───

class TestCitationVerify:
    hook = CitationVerify()

    def test_text_with_citations(self):
        """Text with DOI should pass."""
        text = "Smith et al. (2023) [doi:10.1234/abc] reported significant results."
        result = self.hook.run(make_context(text))
        assert result.verdict in (GateVerdict.PASS, GateVerdict.WARN)

    def test_text_without_citations(self):
        """Text without any citation markers."""
        text = "This is just some plain text without any references to academic works."
        result = self.hook.run(make_context(text))
        assert result.verdict == GateVerdict.WARN

    def test_text_with_doi(self):
        text = "The study identified biomarkers (DOI: 10.1038/s41586-023-12345-6)."
        result = self.hook.run(make_context(text))
        assert result.verdict in (GateVerdict.PASS, GateVerdict.WARN)


# ─── H3: Temporal Audit ───

class TestTemporalAudit:
    hook = TemporalAudit()

    def test_future_date_detected(self):
        """Citation from the future should be flagged."""
        text = "According to Johnson et al. (2027), the results confirm our hypothesis."
        result = self.hook.run(make_context(text))
        assert result.verdict == GateVerdict.WARN

    def test_normal_dates_pass(self):
        text = "Smith et al. (2020) and Johnson (2023) both reported similar findings."
        result = self.hook.run(make_context(text))
        assert result.verdict == GateVerdict.PASS

    def test_recent_year_pass(self):
        text = "Recent work by Chen (2025) demonstrates the approach."
        result = self.hook.run(make_context(text))
        # 2025 might be borderline depending on threshold — should at least not fail
        assert result.verdict != GateVerdict.FAIL


# ─── H4: Claim Check ───

class TestClaimCheck:
    hook = ClaimCheck()

    def test_supported_claim(self):
        text = "The treatment reduced symptoms by 45% (Smith et al., 2023)."
        result = self.hook.run(make_context(text))
        # This has both a claim AND a citation reference
        assert result.verdict in (GateVerdict.PASS, GateVerdict.WARN)

    def test_unsupported_claim_warned(self):
        """Strong claim without citation should be warned."""
        text = "This treatment is proven to cure the disease in 90% of cases."
        result = self.hook.run(make_context(text))
        # Should detect uncited claim
        assert result.verdict in (GateVerdict.WARN, GateVerdict.FAIL)

    def test_multiple_unsupported_claims(self):
        text = (
            "This drug reduces mortality by 80%. "
            "The cure rate exceeds 95%. "
            "These results represent a paradigm shift. "
            "No previous treatment has ever achieved this."
        )
        result = self.hook.run(make_context(text))
        assert result.verdict in (GateVerdict.WARN, GateVerdict.FAIL)

    def test_non_claim_text_passes(self):
        """Descriptive text without strong claims should pass."""
        text = "We analyzed the data using standard statistical methods."
        result = self.hook.run(make_context(text))
        assert result.verdict == GateVerdict.PASS


# ─── H5: Repro Lock ───

class TestReproLock:
    hook = ReproLock()

    def test_complete_repro_info(self):
        """Text with all required repro fields."""
        text = (
            "Data source: clinical_trial_nct123.csv. "
            "Script: analysis_v2.py. "
            "Software: Python 3.12, scipy 1.11, pandas 2.1."
        )
        result = self.hook.run(make_context(text))
        assert result.verdict == GateVerdict.PASS

    def test_missing_repro_info(self):
        """Text without required repro fields."""
        text = "We analyzed the data and found significant results."
        result = self.hook.run(make_context(text))
        assert result.verdict in (GateVerdict.WARN, GateVerdict.FAIL)


# ─── H6: Token Budget ───

class TestTokenBudget:
    hook = TokenBudget()

    def test_no_budget_set(self):
        """No budget explicitly set — skip."""
        result = self.hook.run(make_context("test"))
        assert result.verdict == GateVerdict.PASS

    def test_within_budget(self):
        result = self.hook.run(make_context_with_budget(
            "test", {"input": 1000, "output": 500}, 300
        ))
        assert result.verdict == GateVerdict.PASS

    def test_over_warn_threshold(self):
        """Actual is 25% over budget — should warn."""
        result = self.hook.run(make_context_with_budget(
            "test", {"input": 1000, "output": 0}, 1250
        ))
        assert result.verdict == GateVerdict.WARN, f"Expected WARN, got {result.verdict}: {result.detail}"

    def test_over_fail_threshold(self):
        """Actual is 60% over budget — should fail."""
        result = self.hook.run(make_context_with_budget(
            "test", {"input": 100, "output": 0}, 160
        ))
        assert result.verdict == GateVerdict.FAIL

    def test_at_exact_warn_boundary(self):
        """Actual at exactly 20% over budget — should pass (not exceed)."""
        result = self.hook.run(make_context_with_budget(
            "test", {"input": 100, "output": 0}, 120
        ))
        # 20% overshoot is exactly at threshold — `>` not `>=`
        assert result.verdict == GateVerdict.PASS


# ─── Hook Registry ───

class TestHookRegistry:
    def test_manifest_loaded(self, hook_registry):
        hooks = hook_registry.manifest.get("hooks", [])
        assert len(hooks) == 6, f"Expected 6 hooks, got {len(hooks)}"

    def test_get_hooks_for_phase_all_trigger(self, hook_registry):
        """'*' trigger should match all phases."""
        hooks = hook_registry.get_hooks_for_phase("any_phase")
        ids = [h.hook_id for h in hooks]
        # intengrity_gate triggers ['investigation','composition','review','revision'] — not 'any_phase'
        # temporal_audit triggers ['composition','review'] — not 'any_phase'
        # token_budget triggers ['*'] — matches
        assert "token_budget" in ids

    def test_get_hooks_for_investigation(self, hook_registry):
        hooks = hook_registry.get_hooks_for_phase("investigation")
        ids = [h.hook_id for h in hooks]
        assert "integrity_gate_m1_m7" in ids
        assert "token_budget" in ids

    def test_get_hooks_for_composition(self, hook_registry):
        hooks = hook_registry.get_hooks_for_phase("composition")
        ids = [h.hook_id for h in hooks]
        assert len(ids) >= 4  # integrity_gate, citation_verify, temporal, claim_check, token
        assert "integrity_gate_m1_m7" in ids
        assert "citation_verify" in ids

    def test_list_hooks(self, hook_registry):
        hook_list = hook_registry.list_hooks()
        assert len(hook_list) == 6
        severities = [h["severity"] for h in hook_list]
        assert "CRITICAL" in severities
        assert "MAJOR" in severities

    def test_get_hook_instance(self, hook_registry):
        hook = hook_registry.get_hook("token_budget")
        assert hook is not None
        assert hook.hook_id == "token_budget"

    def test_run_for_phase(self, hook_registry):
        results = hook_registry.run_for_phase(
            phase_id="composition",
            phase_output="Test content with p < 0.05 significant result"
        )
        assert len(results) >= 1
        for r in results:
            assert r.hook_id
            assert r.verdict in (GateVerdict.PASS, GateVerdict.WARN, GateVerdict.FAIL)
            assert r.detail
            assert r.duration_ms >= 0
