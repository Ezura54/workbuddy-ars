"""
CLI end-to-end tests.

Tests the CLI subcommands in a subprocess (pytest-cli or direct).
"""

import os
import sys
import json
import subprocess
import pytest
import tempfile

PYTHON = sys.executable
CLI = os.path.join(os.path.dirname(__file__), "..", "cli.py")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_cli(*args, cwd=None):
    """Run CLI with args, return (stdout, stderr, exit_code)."""
    result = subprocess.run(
        [PYTHON, CLI] + list(args),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=cwd or ROOT,
        env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
    )
    return result.stdout, result.stderr, result.returncode


class TestCliRoute:
    def test_route_writes_json(self):
        stdout, stderr, code = run_cli("route", "写论文")
        assert code == 0, stderr
        assert "academic-paper" in stdout
        assert "full" in stdout

    def test_route_save_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            plan_path = os.path.join(tmpdir, "my_plan")
            stdout, stderr, code = run_cli("route", "审稿", "--save", plan_path)
            assert code == 0
            assert os.path.exists(plan_path + ".plan.json")

    def test_route_pipeline(self):
        stdout, stderr, code = run_cli("route", "ars-full")
        assert code == 0, stderr
        assert "academic-pipeline" in stdout

    def test_route_fallback(self):
        stdout, stderr, code = run_cli("route", "")
        assert code == 0, stderr
        assert "socratic" in stdout


class TestCliHooks:
    def test_hooks_list(self):
        stdout, stderr, code = run_cli("hooks", "list")
        assert code == 0, stderr
        assert "integrity_gate" in stdout
        assert "citation_verify" in stdout
        assert "token_budget" in stdout

    def test_hooks_run(self):
        stdout, stderr, code = run_cli(
            "hooks", "run", "--phase", "composition",
            "--text", "Test with p < 0.05 significant and cited (Smith 2023)."
        )
        assert code == 0, stderr
        assert "PASS" in stdout or "WARN" in stdout or "FAIL" in stdout


class TestCliPassport:
    def test_passport_init_and_summary(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ppath = os.path.join(tmpdir, "test.yaml")

            # Init
            stdout, stderr, code = run_cli("passport", "init", ppath, cwd=ROOT)
            assert code == 0, stderr
            assert os.path.exists(ppath)

            # Summary
            stdout, stderr, code = run_cli("passport", "summary", ppath, cwd=ROOT)
            assert code == 0, f"{stderr}"
            assert "chain_verified" in stdout or "empty" in stdout.lower()

    def test_passport_verify(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ppath = os.path.join(tmpdir, "test.yaml")

            # Init then verify
            run_cli("passport", "init", ppath, cwd=ROOT)
            stdout, stderr, code = run_cli("passport", "verify", ppath, cwd=ROOT)
            assert code == 0, stderr
            assert "VERIFIED" in stdout


class TestCliPlan:
    def test_plan_list(self):
        stdout, stderr, code = run_cli("plan", "list")
        assert code == 0, stderr
        assert "deep-research:full" in stdout
        assert "academic-paper:full" in stdout

    def test_plan_show(self):
        stdout, stderr, code = run_cli(
            "plan", "show", "--workflow", "deep-research", "--mode", "full"
        )
        assert code == 0, stderr
        assert "deep-research:full" in stdout
        assert "Agent" in stdout or "agent" in stdout

    def test_plan_show_invalid(self):
        stdout, stderr, code = run_cli(
            "plan", "show", "--workflow", "nonexistent", "--mode", "full"
        )
        assert code != 0


class TestCliRun:
    def test_run_demo_mode(self):
        """Run in demo mode (non-interactive)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            stdout, stderr, code = run_cli(
                "run", "审稿论文", "--passport-dir", tmpdir, cwd=ROOT
            )
            assert code == 0, stderr
            assert "Pipeline Complete" in stdout
            assert "chain_verified" in stdout

    def test_run_produces_passport(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            stdout, stderr, code = run_cli(
                "run", "ars-reviewer", "--passport-dir", tmpdir, cwd=ROOT
            )
            assert code == 0, stderr
            # Should have created at least one passport file
            files = os.listdir(tmpdir)
            passport_files = [f for f in files if f.endswith(".yaml")]
            assert len(passport_files) >= 1


class TestCliHelp:
    def test_help(self):
        stdout, stderr, code = run_cli("--help")
        assert code == 0, stderr
        assert "route" in stdout
        assert "run" in stdout
        assert "hooks" in stdout

    def test_subcommand_help(self):
        for cmd in ["route", "run", "hooks", "passport", "plan"]:
            stdout, stderr, code = run_cli(cmd, "--help")
            assert code == 0, f"Help failed for {cmd}: {stderr}"
