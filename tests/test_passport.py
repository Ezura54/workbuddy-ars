"""
Passport manager tests: create, record, verify hash chain, summary.
"""

import os
import json
import pytest
from core.protocol import (
    RoutePlan, Phase, AgentSpec,
    GateResult, GateVerdict, Severity,
    HookResult, PassportEntry
)
from core.passport import PassportManager, compute_entry_hash


class TestPassportCreate:
    def test_create_empty(self, temp_passport):
        pm = PassportManager(temp_passport)
        pm.create_empty()
        assert os.path.exists(temp_passport)
        assert pm.passport.schema_version == 2

    def test_create_from_plan(self, temp_passport, sample_plan):
        pm = PassportManager(temp_passport)
        pm.create(sample_plan)
        assert pm.passport.pipeline == "deep-research:full"
        assert pm.passport.token_budget == {"input": 5000, "output": 2000}
        assert pm.passport.token_actual == 0
        assert pm.passport.phases == {}

    def test_create_sets_timestamp(self, temp_passport, sample_plan):
        pm = PassportManager(temp_passport)
        pm.create(sample_plan)
        assert pm.passport.created_at is not None
        assert len(pm.passport.created_at) > 10


class TestPassportRecord:
    def test_record_single_phase(self, temp_passport, sample_plan):
        pm = PassportManager(temp_passport)
        pm.create(sample_plan)

        gate = GateResult(
            phase_id="scoping",
            verdict=GateVerdict.PASS,
            hooks=[],
            timestamp="1234567890"
        )
        pm.record("scoping", gate, [], 500)

        assert "scoping" in pm.passport.phases
        entry = pm.passport.phases["scoping"]
        assert entry.gate_verdict == "PASS"
        assert entry.token_used == 500

    def test_record_updates_hash_chain(self, temp_passport, sample_plan):
        pm = PassportManager(temp_passport)
        pm.create(sample_plan)

        gate1 = GateResult(phase_id="scoping", verdict=GateVerdict.PASS, hooks=[])
        pm.record("scoping", gate1, [], 100)

        gate2 = GateResult(phase_id="composition", verdict=GateVerdict.WARN, hooks=[])
        pm.record("composition", gate2, [], 200)

        assert len(pm.passport.hash_chain) == 2
        assert pm.passport.hash_chain[0]["phase"] == "scoping"
        assert pm.passport.hash_chain[0]["prev"] == "genesis"
        assert pm.passport.hash_chain[1]["phase"] == "composition"
        assert pm.passport.hash_chain[1]["prev"] == pm.passport.hash_chain[0]["hash"]

    def test_record_with_hook_results(self, temp_passport, sample_plan):
        pm = PassportManager(temp_passport)
        pm.create(sample_plan)

        hooks = [
            HookResult(
                hook_id="integrity_gate_m1_m7",
                verdict=GateVerdict.PASS,
                severity=Severity.CRITICAL,
                detail="All clear"
            ),
            HookResult(
                hook_id="token_budget",
                verdict=GateVerdict.WARN,
                severity=Severity.MAJOR,
                detail="Approaching limit"
            ),
        ]
        gate = GateResult.from_hook_results("scoping", hooks)
        pm.record("scoping", gate, hooks, 350)

        entry = pm.passport.phases["scoping"]
        assert entry.hooks["integrity_gate_m1_m7"] == "PASS"
        assert entry.hooks["token_budget"] == "WARN"


class TestPassportHashChain:
    def test_genesis_hash_before_record(self, temp_passport, sample_plan):
        pm = PassportManager(temp_passport)
        pm.create(sample_plan)
        assert pm.passport.latest_hash() == "genesis"

    def test_hash_chain_integrity(self, temp_passport, sample_plan):
        """Record 3 phases and verify the hash chain."""
        pm = PassportManager(temp_passport)
        pm.create(sample_plan)

        for phase_id in ["scoping", "composition", "review"]:
            gate = GateResult(phase_id=phase_id, verdict=GateVerdict.PASS, hooks=[])
            pm.record(phase_id, gate, [], 100)

        assert pm.verify_chain() == True

    def test_tampered_chain_fails(self, temp_passport, sample_plan):
        """Manually tamper a hash and verify detection."""
        pm = PassportManager(temp_passport)
        pm.create(sample_plan)

        gate = GateResult(phase_id="scoping", verdict=GateVerdict.PASS, hooks=[])
        pm.record("scoping", gate, [], 100)

        # Tamper: change the hash in the chain
        pm.passport.hash_chain[0]["hash"] = "tampered_hash_00"
        assert pm.verify_chain() == False

    def test_save_then_reload_chain_intact(self, temp_passport, sample_plan):
        """Hash chain should survive save/load roundtrip."""
        pm = PassportManager(temp_passport)
        pm.create(sample_plan)

        for pid in ["scoping", "composition"]:
            gate = GateResult(phase_id=pid, verdict=GateVerdict.PASS, hooks=[])
            pm.record(pid, gate, [], 100)

        # Reload
        pm2 = PassportManager(temp_passport)
        assert len(pm2.passport.hash_chain) == 2
        assert pm2.verify_chain() == True


class TestPassportSummary:
    def test_summary_after_create(self, temp_passport, sample_plan):
        pm = PassportManager(temp_passport)
        pm.create(sample_plan)
        summary = pm.summary()
        assert summary["pipeline"] == "deep-research:full"
        assert summary["phases_completed"] == 0
        assert summary["chain_verified"] == True

    def test_summary_after_records(self, temp_passport, sample_plan):
        pm = PassportManager(temp_passport)
        pm.create(sample_plan)

        for pid in ["scoping", "composition"]:
            gate = GateResult(phase_id=pid, verdict=GateVerdict.PASS, hooks=[])
            pm.record(pid, gate, [], 100)

        summary = pm.summary()
        assert summary["phases_completed"] == 2
        assert summary["hash_chain_length"] == 2
        assert "scoping" in summary["gates"]
        assert summary["gates"]["scoping"] == "PASS"
        assert summary["chain_verified"] == True


class TestPassportCreateEmpty:
    def test_create_empty_minimal(self, temp_passport):
        pm = PassportManager(temp_passport)
        pm.create_empty()
        assert pm.passport.schema_version == 2
        assert pm.passport.pipeline == ""
        assert pm.passport.phases == {}
        assert os.path.exists(temp_passport)
