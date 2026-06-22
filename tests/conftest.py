"""
Shared fixtures for workbuddy-ars v3.0 tests.
"""

import os
import sys
import json
import tempfile
import pytest

# Ensure workbuddy-ars-v3 is in path
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_THIS_DIR)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from core.protocol import (
    RoutePlan, Phase, AgentSpec, Intent,
    GateResult, GateVerdict, Severity,
    HookResult, Passport, PassportEntry
)
from core.passport import PassportManager
from core.hook_registry import HookRegistry
from router.classifier import Router


@pytest.fixture
def router():
    return Router()


@pytest.fixture
def hook_registry():
    return HookRegistry()


@pytest.fixture
def temp_passport():
    """Create a temp passport file for testing."""
    with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False, mode="w", encoding="utf-8") as f:
        f.write("{}")
        path = f.name
    yield path
    os.unlink(path)


@pytest.fixture
def sample_plan():
    """Minimal 2-phase plan for testing."""
    return RoutePlan(
        workflow="deep-research",
        mode="full",
        skill="academic-deep-research",
        description="Test plan",
        phases=[
            Phase(
                id="scoping",
                name="Scoping",
                agents=[
                    AgentSpec(
                        id="test_agent_1",
                        role="Test agent for scoping",
                        phase="scoping",
                        inputs=["user_input"],
                        outputs=["scoping_result"]
                    )
                ],
                hooks=["integrity_gate_m1_m7"],
                blocking=False
            ),
            Phase(
                id="composition",
                name="Composition",
                agents=[
                    AgentSpec(
                        id="test_agent_2",
                        role="Test agent for composition",
                        phase="composition",
                        inputs=["scoping_result"],
                        outputs=["draft"],
                        parallel=True
                    ),
                    AgentSpec(
                        id="test_agent_3",
                        role="Second parallel agent",
                        phase="composition",
                        inputs=["scoping_result"],
                        outputs=["additional"],
                        parallel=True
                    )
                ],
                hooks=["integrity_gate_m1_m7", "citation_verify", "claim_check"],
                blocking=True,
                hard_cap=10000
            )
        ],
        estimated_tokens={"input": 5000, "output": 2000},
        mandatory_gates=["scoping", "composition"],
        intent=Intent(workflow="deep-research", mode="full", confidence="high")
    )


@pytest.fixture
def sample_plan_reviewer():
    """3-phase reviewer plan (matches full reviewer workflow)."""
    return RoutePlan(
        workflow="academic-paper-reviewer",
        mode="full",
        skill="academic-paper-reviewer",
        phases=[
            Phase(id="field_analysis", name="Field Analysis",
                  agents=[AgentSpec(id="fa", role="Field analyst", phase="field_analysis")]),
            Phase(id="parallel_review", name="Parallel Review",
                  agents=[
                      AgentSpec(id="r1", role="Reviewer 1", phase="parallel_review", parallel=True),
                      AgentSpec(id="r2", role="Reviewer 2", phase="parallel_review", parallel=True),
                      AgentSpec(id="r3", role="Reviewer 3", phase="parallel_review", parallel=True),
                  ]),
            Phase(id="editorial_synthesis", name="Editorial Synthesis",
                  agents=[AgentSpec(id="es", role="Editor", phase="editorial_synthesis")]),
        ]
    )
