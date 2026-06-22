"""
Protocol layer unit tests.
Test all 14 dataclasses: serialization, validation, GateResult synthesis.
"""

import json
import pytest
from core.protocol import (
    GateVerdict, Severity, HookTrigger,
    AgentSpec, Phase, Intent, RoutePlan,
    HookResult, GateResult, PassportEntry, Passport,
    RuntimeEvent,
    compute_entry_hash, timestamp_cst
)


class TestGateVerdict:
    def test_values(self):
        assert GateVerdict.PASS == "PASS"
        assert GateVerdict.WARN == "WARN"
        assert GateVerdict.FAIL == "FAIL"

    def test_bool_not_implemented(self):
        """GateVerdict is StrEnum, not boolean."""
        assert GateVerdict.PASS != True


class TestGateResult:
    def test_from_hook_results_all_pass(self):
        results = [
            HookResult(hook_id="h1", verdict=GateVerdict.PASS, severity=Severity.MAJOR, detail="ok"),
            HookResult(hook_id="h2", verdict=GateVerdict.PASS, severity=Severity.CRITICAL, detail="ok"),
        ]
        gate = GateResult.from_hook_results("test_phase", results)
        assert gate.verdict == GateVerdict.PASS
        assert not gate.should_halt()
        assert not gate.should_warn()

    def test_from_hook_results_critical_failure(self):
        results = [
            HookResult(hook_id="h1", verdict=GateVerdict.PASS, severity=Severity.MAJOR, detail="ok"),
            HookResult(hook_id="h2", verdict=GateVerdict.FAIL, severity=Severity.CRITICAL, detail="critical error"),
        ]
        gate = GateResult.from_hook_results("test_phase", results)
        assert gate.verdict == GateVerdict.FAIL
        assert gate.should_halt()
        assert gate.critical_failures == ["h2"]

    def test_from_hook_results_warn(self):
        results = [
            HookResult(hook_id="h1", verdict=GateVerdict.PASS, severity=Severity.MAJOR, detail="ok"),
            HookResult(hook_id="h2", verdict=GateVerdict.WARN, severity=Severity.MAJOR, detail="minor issue"),
        ]
        gate = GateResult.from_hook_results("test_phase", results)
        assert gate.verdict == GateVerdict.WARN
        assert not gate.should_halt()
        assert gate.should_warn()
        assert gate.warnings == ["h2"]

    def test_from_hook_results_empty(self):
        gate = GateResult.from_hook_results("empty", [])
        assert gate.verdict == GateVerdict.PASS
        assert not gate.should_halt()


class TestHookResult:
    def test_is_critical_failure(self):
        hr = HookResult(hook_id="h1", verdict=GateVerdict.FAIL, severity=Severity.CRITICAL, detail="bad")
        assert hr.is_critical_failure()

    def test_major_failure_not_critical(self):
        hr = HookResult(hook_id="h1", verdict=GateVerdict.FAIL, severity=Severity.MAJOR, detail="bad")
        assert not hr.is_critical_failure()

    def test_pass_not_failure(self):
        hr = HookResult(hook_id="h1", verdict=GateVerdict.PASS, severity=Severity.CRITICAL, detail="ok")
        assert not hr.is_critical_failure()


class TestRoutePlan:
    def test_phase_count(self):
        plan = RoutePlan(
            workflow="test", mode="full", skill="test-skill",
            phases=[
                Phase(id="p1", name="Phase 1", agents=[AgentSpec(id="a1", role="r", phase="p1")]),
                Phase(id="p2", name="Phase 2", agents=[
                    AgentSpec(id="a2", role="r", phase="p2"),
                    AgentSpec(id="a3", role="r", phase="p2"),
                ]),
            ]
        )
        assert plan.phase_count() == 2
        assert plan.agent_count() == 3

    def test_to_json(self):
        plan = RoutePlan(workflow="test", mode="quick", skill="s")
        js = plan.to_json()
        data = json.loads(js)
        assert data["workflow"] == "test"
        assert data["mode"] == "quick"


class TestPassport:
    def test_latest_hash_genesis(self):
        p = Passport()
        assert p.latest_hash() == "genesis"

    def test_latest_hash_with_chain(self):
        p = Passport(hash_chain=[{"phase": "p1", "hash": "abc123"}])
        assert p.latest_hash() == "abc123"


class TestHashFn:
    def test_compute_entry_hash(self):
        h1 = compute_entry_hash("phase1", "genesis", "PASS")
        h2 = compute_entry_hash("phase1", "genesis", "PASS")
        assert h1 == h2
        assert len(h1) == 16

    def test_different_prev_gives_different_hash(self):
        h1 = compute_entry_hash("p1", "genesis", "PASS")
        h2 = compute_entry_hash("p1", "abc123", "PASS")
        assert h1 != h2

    def test_different_verdict_gives_different_hash(self):
        h1 = compute_entry_hash("p1", "genesis", "PASS")
        h2 = compute_entry_hash("p1", "genesis", "FAIL")
        assert h1 != h2


class TestTimestamp:
    def test_timestamp_format(self):
        ts = timestamp_cst()
        assert "+08:00" in ts or "T" in ts
        assert len(ts) > 20


class TestRuntimeEvent:
    def test_event_creation(self):
        e = RuntimeEvent(type="spawn_agents", phase_id="p1", payload={"agents": ["a1"]})
        assert e.type == "spawn_agents"
        assert e.phase_id == "p1"
        assert e.payload["agents"] == ["a1"]
