#!/usr/bin/env python3
"""
workbuddy-ars v3.0 — Unified CLI

统一命令行入口，串联 Router → Runtime → Hooks → Passport 全链路。

用法:
    python cli.py route "帮我写一篇论文"              # 仅路由
    python cli.py run "审稿这篇论文"                   # 全流程执行
    python cli.py hooks list                           # 列出所有 hooks
    python cli.py hooks run --phase investigation --text "..."
    python cli.py passport init
    python cli.py passport summary passport.yaml
    python cli.py passport verify passport.yaml
    python cli.py plan show --workflow deep-research --mode full
        --mode full
"""

import argparse
import json
import os
import sys
import yaml

# Fix Windows GBK encoding
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace") if hasattr(sys.stdout, "reconfigure") else None

# Ensure workbuddy-ars-v3 is in PYTHONPATH
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from router.classifier import Router
from core.protocol import timestamp_cst
from core.passport import PassportManager
from core.hook_registry import HookRegistry
from hooks.base import HookContext


# ═══════════════════════════════════════════════
# CLI Handlers
# ═══════════════════════════════════════════════

def cmd_route(args):
    """路由命令：意图分类"""
    router = Router()
    plan = router.route(args.input)

    print(f"\n{'='*50}")
    print(f"  Route Plan")
    print(f"{'='*50}")
    print(f"  Workflow:  {plan.workflow}")
    print(f"  Mode:      {plan.mode}")
    print(f"  Skill:     {plan.skill}")
    print(f"  Confidence: {plan.intent.confidence if plan.intent else 'N/A'}")
    if plan.intent and plan.intent.matched_pattern:
        print(f"  Matched:   {plan.intent.matched_pattern}")
    print(f"\n  Plan JSON:")
    print(plan.to_json())

    if args.save:
        path = args.save
        if not path.endswith(".json"):
            path += ".plan.json"
        with open(path, "w", encoding="utf-8") as f:
            f.write(plan.to_json())
        print(f"\n  Plan saved to: {path}")


def cmd_run(args):
    """全流程执行：Router → Runtime → Hooks → Passport"""
    from agents.teams_loader import load_teams  # Lazy import
    from core.runtime import Runtime

    # 1. Router
    router = Router()
    plan = router.route(args.input)

    # 2. 加载 Agent teams 并补充 phases
    teams = load_teams()
    team_key = f"{plan.workflow}:{plan.mode}"
    team_def = teams.get(team_key, {})

    if team_def and "phases" in team_def:
        from core.protocol import Phase, AgentSpec
        for pdef in team_def["phases"]:
            agents = [
                AgentSpec(
                    id=a["id"], role=a["role"],
                    phase=pdef["id"],
                    inputs=a.get("inputs", []),
                    outputs=a.get("outputs", []),
                    parallel=a.get("parallel", False),
                    gate=a.get("gate"),
                    tools=a.get("tools", [])
                )
                for a in pdef.get("agents", [])
            ]
            plan.phases.append(Phase(
                id=pdef["id"], name=pdef["name"],
                agents=agents, blocking=pdef.get("blocking", False)
            ))

    # 3. Paths
    os.makedirs(args.passport_dir, exist_ok=True)
    passport_path = os.path.join(
        args.passport_dir,
        f"{plan.workflow}_{plan.mode}_{timestamp_cst().replace(':', '-')}.yaml"
    )

    # 4. Runtime
    hook_registry = HookRegistry()
    runtime = Runtime(passport_path, hook_registry)

    print(f"\n{'='*50}")
    print(f"  workbuddy-ars v3.0 — Runtime")
    print(f"{'='*50}")
    print(f"  Workflow: {plan.workflow}")
    print(f"  Mode:     {plan.mode}")
    print(f"  Phases:   {len(plan.phases)}")
    print(f"  Agents:   {plan.agent_count()}")
    print(f"  Passport: {passport_path}")
    print(f"{'='*50}\n")

    events = runtime.execute(plan)
    agent_outputs = None

    while True:
        try:
            event = events.send(agent_outputs)
        except StopIteration:
            break

        if event.type == "plan_loaded":
            print(f"[RUNTIME] Plan loaded: {event.payload['phases']} phases, "
                  f"{event.payload['agents']} agents")

        elif event.type == "spawn_agents":
            print(f"\n[PHASE] {event.payload['phase']} ({event.phase_id})")
            print(f"  Agents: {[a['agent_id'] for a in event.payload['agents']]}")
            print(f"  Parallel: {event.payload['parallel']}")

            if args.interactive:
                # In interactive mode, ask user to provide agent outputs
                agent_outputs = {}
                for agent in event.payload["agents"]:
                    print(f"  → Agent [{agent['agent_id']}]: {agent['role']}")
                    output = input(f"    Enter output (or 'skip'): ")
                    if output and output != "skip":
                        agent_outputs[agent["agent_id"]] = output
                    else:
                        agent_outputs[agent["agent_id"]] = (
                            f"[Simulated output from {agent['agent_id']}]"
                        )
            else:
                # Non-interactive: mock outputs for demo
                agent_outputs = {
                    a["agent_id"]: f"[Demo output from {a['agent_id']}: "
                                   f"role={a['role']}]"
                    for a in event.payload["agents"]
                }

        elif event.type == "hook_result":
            verdict_icon = {"PASS": "✓", "WARN": "△", "FAIL": "✗"}
            icon = verdict_icon.get(event.payload["verdict"], "?")
            print(f"  {icon} Hook [{event.payload['hook_id']}]: "
                  f"{event.payload['verdict']} ({event.payload['severity']}) "
                  f"— {event.payload['detail'][:80]}")

        elif event.type == "gate_result":
            print(f"\n  ═══ GATE: {event.payload['phase']} → "
                  f"{event.payload['verdict']} ═══")
            if event.payload["critical_failures"]:
                print(f"  CRITICAL FAILURES: {event.payload['critical_failures']}")
            if event.payload["warnings"]:
                print(f"  Warnings: {event.payload['warnings']}")

        elif event.type == "pipeline_halted":
            print(f"\n  ⛔ PIPELINE HALTED: {event.payload['reason']}")
            print(f"  Critical failures: {event.payload['critical_failures']}")
            print(f"  See passport: {event.payload['passport']}")

        elif event.type == "complete":
            print(f"\n{'='*50}")
            print(f"  Pipeline Complete")
            print(f"{'='*50}")
            print(json.dumps(event.payload, ensure_ascii=False, indent=2))

        elif event.type == "ask_user":
            print(f"\n[ASK] {event.payload['message']}")
            response = input("  [y/N]: ").strip().lower()
            agent_outputs = {"continue": response in ("y", "yes")}


def cmd_hooks(args):
    """Hook 管理命令"""
    registry = HookRegistry()

    if args.action == "list":
        print(f"\nRegistered Hooks ({len(registry.manifest.get('hooks', []))}):")
        print(f"{'='*50}")
        for h in registry.list_hooks():
            print(f"  [{h['severity']}] {h['id']}")
            print(f"       Phases: {h['trigger_phases']}")
            print(f"       {h['description'][:80]}")

    elif args.action == "run":
        if not args.phase:
            print("Error: --phase required")
            sys.exit(1)

        results = registry.run_for_phase(
            phase_id=args.phase,
            phase_output=args.text or "",
            trigger="post_phase"
        )
        for r in results:
            icon = {"PASS": "✓", "WARN": "△", "FAIL": "✗"}[r.verdict.value]
            print(f"{icon} [{r.hook_id}] {r.verdict.value} ({r.severity.value}) "
                  f"— {r.detail} ({r.duration_ms}ms)")


def cmd_passport(args):
    """Passport 管理命令"""
    if args.action == "init":
        pm = PassportManager(args.path)
        pm.create_empty()
        print(f"Passport created: {args.path}")

    elif args.action == "summary":
        if not os.path.exists(args.path):
            print(f"Error: Passport not found: {args.path}")
            sys.exit(1)
        pm = PassportManager(args.path)
        print(json.dumps(pm.summary(), ensure_ascii=False, indent=2))

    elif args.action == "verify":
        if not os.path.exists(args.path):
            print(f"Error: Passport not found: {args.path}")
            sys.exit(1)
        pm = PassportManager(args.path)
        if pm.verify_chain():
            print("Hash chain VERIFIED ✓")
        else:
            print("Hash chain BROKEN ✗")
            sys.exit(1)


def cmd_plan(args):
    """Plan 查看命令"""
    from agents.teams_loader import load_teams

    teams = load_teams()

    if args.action == "show":
        key = f"{args.workflow}:{args.mode}"
        team = teams.get(key)
        if not team:
            print(f"Error: No team defined for '{key}'")
            print(f"Available: {list(teams.keys())[:20]}")
            sys.exit(1)

        print(f"\nTeam: {key}")
        print(f"Description: {team.get('description', 'N/A')}")
        print(f"{'='*50}")
        for phase in team.get("phases", []):
            print(f"\n  Phase: {phase['id']} ({phase['name']})")
            if phase.get("blocking"):
                print(f"    [BLOCKING — user confirmation required]")
            for agent in phase.get("agents", []):
                parallel = "∥" if agent.get("parallel") else "→"
                gate = f" [GATE: {agent['gate']}]" if agent.get("gate") else ""
                print(f"    {parallel} {agent['id']}")
                print(f"      Role: {agent['role']}")
                print(f"      In: {agent.get('inputs', [])}")
                print(f"      Out: {agent.get('outputs', [])}{gate}")

    elif args.action == "list":
        for key, team in teams.items():
            print(f"  {key}: {team.get('description', 'N/A')}")


# ═══════════════════════════════════════════════
# Teams Loader
# ═══════════════════════════════════════════════

# This is duplicated here for CLI simplicity; also usable as import.
def _load_teams():
    teams_path = os.path.join(_THIS_DIR, "agents", "teams.yaml")
    with open(teams_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data.get("teams", {})


# ═══════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="workbuddy-ars v3.0 — Academic Research Suite CLI"
    )
    sub = parser.add_subparsers(dest="command", help="Subcommands")

    # ─── route ───
    route_parser = sub.add_parser("route", help="Route user input → plan")
    route_parser.add_argument("input", help="User input text")
    route_parser.add_argument("--save", help="Save plan to file")
    route_parser.set_defaults(func=cmd_route)

    # ─── run ───
    run_parser = sub.add_parser("run", help="Full pipeline execution")
    run_parser.add_argument("input", help="User input text")
    run_parser.add_argument("--passport-dir", default="./passports",
                           help="Directory for passport files")
    run_parser.add_argument("--interactive", action="store_true",
                           help="Interactive mode (prompt for agent outputs)")
    run_parser.set_defaults(func=cmd_run)

    # ─── hooks ───
    hooks_parser = sub.add_parser("hooks", help="Hook management")
    hooks_sub = hooks_parser.add_subparsers(dest="action")

    hooks_list = hooks_sub.add_parser("list", help="List all hooks")
    hooks_list.set_defaults(func=cmd_hooks)

    hooks_run = hooks_sub.add_parser("run", help="Run hooks for a phase")
    hooks_run.add_argument("--phase", required=True, help="Phase ID")
    hooks_run.add_argument("--text", help="Phase output text to check")
    hooks_run.set_defaults(func=cmd_hooks)

    # ─── passport ───
    passport_parser = sub.add_parser("passport", help="Passport management")
    passport_sub = passport_parser.add_subparsers(dest="action")

    p_init = passport_sub.add_parser("init", help="Create new passport")
    p_init.add_argument("path", help="Passport file path")
    p_init.set_defaults(func=cmd_passport)

    p_summary = passport_sub.add_parser("summary", help="Show passport summary")
    p_summary.add_argument("path", help="Passport file path")
    p_summary.set_defaults(func=cmd_passport)

    p_verify = passport_sub.add_parser("verify", help="Verify hash chain")
    p_verify.add_argument("path", help="Passport file path")
    p_verify.set_defaults(func=cmd_passport)

    # ─── plan ───
    plan_parser = sub.add_parser("plan", help="View agent team plans")
    plan_sub = plan_parser.add_subparsers(dest="action")

    plan_show = plan_sub.add_parser("show", help="Show specific team plan")
    plan_show.add_argument("--workflow", required=True, help="Workflow name")
    plan_show.add_argument("--mode", default="full", help="Mode name")
    plan_show.set_defaults(func=cmd_plan)

    plan_list = plan_sub.add_parser("list", help="List all available teams")
    plan_list.set_defaults(func=cmd_plan)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    args.func(args)


if __name__ == "__main__":
    # Patch: provide load_teams for cmd_run and cmd_plan
    import sys as _sys
    _sys.modules["agents"] = type(_sys)("agents")
    _sys.modules["agents"].__path__ = [os.path.join(_THIS_DIR, "agents")]
    _sys.modules["agents.teams_loader"] = type(_sys)("agents.teams_loader")
    _sys.modules["agents.teams_loader"].load_teams = _load_teams

    main()
