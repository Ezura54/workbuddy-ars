"""
Academic Pipeline Full-Runtime Planner (WorkBuddy Native)

Deterministic routing engine: takes a user's natural language request and
produces a JSON route plan mapping to the correct workflow + mode + agent sequence.

Usage:
    python planner.py "I want to write a paper on AI in education"
    python planner.py "审稿：帮我审查这篇论文"
    python planner.py --json
"""

import json
import re
import sys
from typing import Dict, List, Optional, Any

# ──────────────────────────────────────────────────────────
# Route Definitions
# ──────────────────────────────────────────────────────────

WORKFLOWS = {
    "deep-research": {
        "skill": "academic-deep-research",
        "description": "Deep academic research with 7 modes",
        "modes": {
            "socratic": {
                "agents": ["socratic_mentor_agent", "research_question_agent", "research_architect_agent"],
                "checkpoints": ["RQ_converged", "user_confirmed"]
            },
            "full": {
                "agents": [
                    "research_question_agent", "research_architect_agent",
                    "bibliography_agent", "source_verification_agent",
                    "synthesis_agent", "report_compiler_agent",
                    "editor_in_chief_agent", "devils_advocate_agent", "ethics_review_agent"
                ],
                "phases": ["scoping", "investigation", "analysis", "composition", "review", "revision"],
                "gates": ["phase1_user_confirm"]
            },
            "quick": {
                "agents": ["research_question_agent", "bibliography_agent", "source_verification_agent", "report_compiler_agent"]
            },
            "lit-review": {
                "agents": ["bibliography_agent", "source_verification_agent", "synthesis_agent", "report_compiler_agent"]
            },
            "fact-check": {
                "agents": ["source_verification_agent"]
            },
            "review": {
                "agents": ["editor_in_chief_agent", "devils_advocate_agent", "ethics_review_agent"]
            },
            "systematic-review": {
                "agents": ["research_question_agent", "research_architect_agent",
                          "bibliography_agent", "source_verification_agent",
                          "synthesis_agent", "report_compiler_agent",
                          "editor_in_chief_agent", "devils_advocate_agent",
                          "ethics_review_agent", "risk_of_bias_agent",
                          "meta_analysis_agent", "monitoring_agent"]
            }
        }
    },
    "academic-paper": {
        "skill": "academic-paper-writer",
        "description": "Academic paper writing with 10 modes",
        "modes": {
            "full": {
                "agents": ["intake_agent", "literature_strategist_agent",
                          "structure_architect_agent", "argument_builder_agent",
                          "draft_writer_agent", "citation_compliance_agent",
                          "abstract_bilingual_agent", "peer_reviewer_agent",
                          "formatter_agent", "visualization_agent"],
                "phases": ["config", "research", "architecture", "argumentation",
                          "drafting", "citations_abstract", "peer_review", "format"],
                "gates": ["config_confirmed", "outline_approved"]
            },
            "plan": {
                "agents": ["intake_agent", "socratic_mentor_agent"],
                "gates": ["all_sections_planned"]
            },
            "outline-only": {
                "agents": ["intake_agent", "structure_architect_agent"]
            },
            "revision": {
                "agents": ["draft_writer_agent", "revision_coach_agent"]
            },
            "revision-coach": {
                "agents": ["revision_coach_agent"]
            },
            "abstract-only": {
                "agents": ["abstract_bilingual_agent"]
            },
            "lit-review": {
                "agents": ["intake_agent", "literature_strategist_agent",
                          "synthesis_agent", "report_compiler_agent"]
            },
            "format-convert": {
                "agents": ["formatter_agent"]
            },
            "citation-check": {
                "agents": ["citation_compliance_agent"]
            },
            "disclosure": {
                "agents": ["formatter_agent"]
            }
        }
    },
    "academic-paper-reviewer": {
        "skill": "academic-paper-reviewer",
        "description": "Multi-perspective peer review with 6 modes",
        "modes": {
            "full": {
                "agents": ["field_analyst_agent", "eic_agent", "methodology_reviewer_agent",
                          "domain_reviewer_agent", "perspective_reviewer_agent",
                          "devils_advocate_reviewer_agent", "editorial_synthesizer_agent"],
                "phases": ["field_analysis", "parallel_review", "editorial_synthesis"]
            },
            "re-review": {
                "agents": ["field_analyst_agent", "eic_agent", "editorial_synthesizer_agent"]
            },
            "quick": {
                "agents": ["field_analyst_agent", "eic_agent"]
            },
            "methodology-focus": {
                "agents": ["field_analyst_agent", "eic_agent", "methodology_reviewer_agent"]
            },
            "guided": {
                "agents": ["field_analyst_agent", "eic_agent", "methodology_reviewer_agent",
                          "domain_reviewer_agent", "perspective_reviewer_agent",
                          "devils_advocate_reviewer_agent", "editorial_synthesizer_agent"],
                "socratic": True
            },
            "calibration": {
                "agents": ["field_analyst_agent", "eic_agent", "methodology_reviewer_agent",
                          "domain_reviewer_agent", "perspective_reviewer_agent",
                          "devils_advocate_reviewer_agent", "editorial_synthesizer_agent"],
                "repeat": 5
            }
        }
    },
    "academic-pipeline": {
        "skill": "academic-pipeline",
        "description": "10-stage end-to-end orchestrator",
        "stages": [
            {"id": 1, "name": "RESEARCH", "workflow": "deep-research", "mode": "full"},
            {"id": 2, "name": "WRITE", "workflow": "academic-paper", "mode": "full"},
            {"id": "2.5", "name": "INTEGRITY", "gate": "integrity_gate_25"},
            {"id": 3, "name": "REVIEW", "workflow": "academic-paper-reviewer", "mode": "full"},
            {"id": "3-4", "name": "COACHING", "gate": "socratic_coaching"},
            {"id": 4, "name": "REVISE", "workflow": "academic-paper", "mode": "revision"},
            {"id": "3prime", "name": "RE-REVIEW", "workflow": "academic-paper-reviewer", "mode": "re-review"},
            {"id": "4prime", "name": "RE-REVISE", "workflow": "academic-paper", "mode": "revision"},
            {"id": "4.5", "name": "FINAL_INTEGRITY", "gate": "integrity_gate_45"},
            {"id": 5, "name": "FINALIZE", "workflow": "academic-paper", "mode": "format-convert"},
            {"id": 6, "name": "PROCESS_SUMMARY", "gate": "collaboration_depth"}
        ]
    },
    "experiment-agent": {
        "skill": "experiment-agent",
        "description": "Experiment execution and validation",
        "modes": {
            "run": {},
            "manage": {},
            "validate": {},
            "plan": {}
        }
    }
}

# ──────────────────────────────────────────────────────────
# Route Classifier — Language-Agnostic Intent Detection
# ──────────────────────────────────────────────────────────

ROUTE_RULES = [
    # Codex-style aliases — exact match (highest priority)
    # ars-plan
    {
        "workflow": "academic-paper",
        "mode": "plan",
        "patterns": [r"\bars-plan\b"]
    },
    # ars-outline
    {
        "workflow": "academic-paper",
        "mode": "outline-only",
        "patterns": [r"\bars-outline\b"]
    },
    # ars-full
    {
        "workflow": "academic-pipeline",
        "mode": "full",
        "patterns": [r"\bars-full\b"]
    },
    # ars-reviewer
    {
        "workflow": "academic-paper-reviewer",
        "mode": "full",
        "patterns": [r"\bars-reviewer\b"]
    },
    # ars-lit-review
    {
        "workflow": "academic-paper",
        "mode": "lit-review",
        "patterns": [r"\bars-lit-review\b"]
    },
    # ars-citation-check
    {
        "workflow": "academic-paper",
        "mode": "citation-check",
        "patterns": [r"\bars-citation-check\b"]
    },
    # ars-format-convert
    {
        "workflow": "academic-paper",
        "mode": "format-convert",
        "patterns": [r"\bars-format-convert\b"]
    },
    # ars-revision
    {
        "workflow": "academic-paper",
        "mode": "revision",
        "patterns": [r"\bars-revision\b"]
    },
    # ars-revision-coach
    {
        "workflow": "academic-paper",
        "mode": "revision-coach",
        "patterns": [r"\bars-revision-coach\b"]
    },
    # ars-abstract
    {
        "workflow": "academic-paper",
        "mode": "abstract-only",
        "patterns": [r"\bars-abstract\b"]
    },
    # ars-disclosure
    {
        "workflow": "academic-paper",
        "mode": "disclosure",
        "patterns": [r"\bars-disclosure\b"]
    },
    # $academic-research-suite → classify by intent
    {
        "workflow": "academic-pipeline",
        "mode": "full",
        "patterns": [r"\$?academic-research-suite.*(?:full|complete|pipeline|end.to.end|全流程|完整|一键)"]
    },
    {
        "workflow": "academic-paper-reviewer",
        "mode": "full",
        "patterns": [r"\$?academic-research-suite.*(?:review|审稿|审查|评审|reviewer|critique)"]
    },
    {
        "workflow": "deep-research",
        "mode": "socratic",
        "patterns": [r"\$?academic-research-suite.*(?:narrow|guide|引导|not.sure|不确定|socratic|苏格拉底)"]
    },
    {
        "workflow": "academic-paper",
        "mode": "full",
        "patterns": [r"\$?academic-research-suite.*(?:write|paper|写|论文)"]
    },
    {
        "workflow": "deep-research",
        "mode": "full",
        "patterns": [r"\$?academic-research-suite.*(?:research|研究|literature)"]
    },
    # Pipeline (highest priority)
    {
        "workflow": "academic-pipeline",
        "patterns": [
            r"(?:完整|全流程|端到端|从研究到论文|end.to.end|full.pipeline|一[键键]研究)",
            r"(?:帮我完成.*研究.*论文|开始研究并写论文|学术.*流水线)",
            r"(?:research.*write.*review|do.*everything|整个.*流程)"
        ]
    },
    # Reviewer
    {
        "workflow": "academic-paper-reviewer",
        "mode": "full",
        "patterns": [
            r"(?:审稿|审查|评审论文|同行评审|review.*paper|peer.review|manuscript.review)",
            r"(?:审阅|模拟审稿|编辑审查|review.*this|critique|帮助.*评估|评价.*论文)"
        ]
    },
    {
        "workflow": "academic-paper-reviewer",
        "mode": "re-review",
        "patterns": [
            r"(?:再审|重新审稿|verification.review|re.review|check.revision)"
        ]
    },
    {
        "workflow": "academic-paper-reviewer",
        "mode": "quick",
        "patterns": [
            r"(?:快速审稿|quick.review|fast.review|快速评估.*论文)"
        ]
    },
    {
        "workflow": "academic-paper-reviewer",
        "mode": "methodology-focus",
        "patterns": [
            r"(?:方法.*审稿|methodology.*review|check.methodology|检查方法|检查.*方法论|方法论.*问题)",
            r"(?:focus.*methodology|methodology.*focus|方法.*审查)"
        ]
    },
    {
        "workflow": "academic-paper-reviewer",
        "mode": "calibration",
        "patterns": [
            r"(?:校准审稿|calibrat.*reviewer|measure.*accuracy)"
        ]
    },
    # Experiment Agent (before generic patterns)
    {
        "workflow": "experiment-agent",
        "mode": "run",
        "patterns": [
            r"(?:运行实验|跑实验|执行.*脚本|run.experiment|execute.script|跑.*分析|运行.*分析|运行.*py|运行.*R)",
            r"(?:python.*analysis|Rscript.*analysis|\.py$|\.R$)"
        ]
    },
    {
        "workflow": "experiment-agent",
        "mode": "manage",
        "patterns": [
            r"(?:人类研究|问卷|IRB|伦理.*研究|human.study|participant)"
        ]
    },
    {
        "workflow": "experiment-agent",
        "mode": "validate",
        "patterns": [
            r"(?:统计校验|验证结果|可复现|reproducib|statistical.check|verify.*result|检查.*结果.*可靠)"
        ]
    },
    {
        "workflow": "experiment-agent",
        "mode": "plan",
        "patterns": [
            r"(?:设计实验|实验设计|design.experiment|规划.*实验)"
        ]
    },
    # Deep Research — Socratic (detect uncertainty / guidance intent)
    {
        "workflow": "deep-research",
        "mode": "socratic",
        "patterns": [
            r"(?:引导.研究|引导我|帮我厘清|帮我想想|不太确定|还不太清楚)",
            r"(?:guide.my.research|help.me.think|not.sure|unclear|narrow)",
            r"(?:感兴趣.*但|有兴趣.*但|想写.*但|want.to.write.*but)"
        ]
    },
    # Deep Research — Systematic Review
    {
        "workflow": "deep-research",
        "mode": "systematic-review",
        "patterns": [
            r"(?:系统综述|systematic.review|PRISMA|meta.analysis|元分析)"
        ]
    },
    # Deep Research — Fact Check
    {
        "workflow": "deep-research",
        "mode": "fact-check",
        "patterns": [
            r"(?:事实核查|fact.check|核实|验证.*事实|check.*these.claim)"
        ]
    },
    # Deep Research — Quick
    {
        "workflow": "deep-research",
        "mode": "quick",
        "patterns": [
            r"(?:快速.*研究|快速简报|quick.brief|quick.research|快速.*了解)"
        ]
    },
    # Academic Paper — Plan
    {
        "workflow": "academic-paper",
        "mode": "plan",
        "patterns": [
            r"(?:帮我规划论文|引导我写|逐步写|guide.*paper|help.*plan.*paper|step.by.step)"
        ]
    },
    # Academic Paper — Outline
    {
        "workflow": "academic-paper",
        "mode": "outline-only",
        "patterns": [
            r"(?:论文大纲|paper.outline|outline.only|只需要.*大纲)"
        ]
    },
    # Academic Paper — Abstract
    {
        "workflow": "academic-paper",
        "mode": "abstract-only",
        "patterns": [
            r"(?:写摘要|abstract.only|bilingual.abstract|只需要.*摘要)"
        ]
    },
    # Academic Paper — Revision
    {
        "workflow": "academic-paper",
        "mode": "revision",
        "patterns": [
            r"(?:修改论文|revise|revision|审稿意见.*修改|reviewer.comment.*revis)"
        ]
    },
    # Academic Paper — Revision Coach
    {
        "workflow": "academic-paper",
        "mode": "revision-coach",
        "patterns": [
            r"(?:解析审稿意见|parse.review|revision.coach|revision.roadmap)"
        ]
    },
    # Academic Paper — Citation Check
    {
        "workflow": "academic-paper",
        "mode": "citation-check",
        "patterns": [
            r"(?:检查引用|citation.check|check.citation|引用验证)"
        ]
    },
    # Academic Paper — Format Convert
    {
        "workflow": "academic-paper",
        "mode": "format-convert",
        "patterns": [
            r"(?:转LaTeX|转换格式|format.convert|convert.*format|转.*PDF|转.*docx)"
        ]
    },
    # Academic Paper — Disclosure
    {
        "workflow": "academic-paper",
        "mode": "disclosure",
        "patterns": [
            r"(?:AI.*声明|AI.disclosure|使用声明|AI.*use.*statement)"
        ]
    },
    # Default: Academic Paper Full (writing intent)
    {
        "workflow": "academic-paper",
        "mode": "full",
        "patterns": [
            r"(?:写.*论文|写一篇|write.*paper|draft.*paper|写.*文章|学术论文|paper.*writing)"
        ]
    },
    # Default: Deep Research Full (research intent)
    {
        "workflow": "deep-research",
        "mode": "full",
        "patterns": [
            r"(?:研究|research|文献综述|literature.review)"
        ]
    }
]


def classify_intent(user_input: str) -> Dict[str, Any]:
    """Classify user intent into workflow + mode + confidence."""
    text = user_input.lower().strip()
    
    for rule in ROUTE_RULES:
        for pattern in rule["patterns"]:
            if re.search(pattern, text, re.IGNORECASE):
                return {
                    "workflow": rule["workflow"],
                    "mode": rule.get("mode", "full"),
                    "matched_pattern": pattern,
                    "confidence": "high" if "full" in (rule.get("mode") or "full") else "medium"
                }
    
    # Fallback: Socratic deep research (safest default for ambiguous input)
    return {
        "workflow": "deep-research",
        "mode": "socratic",
        "matched_pattern": "fallback",
        "confidence": "low",
        "reason": "ambiguous_intent_defaults_to_socratic"
    }


def generate_route_plan(user_input: str, context: Optional[Dict] = None) -> Dict[str, Any]:
    """Generate deterministic route plan from user input."""
    
    intent = classify_intent(user_input)
    wf_name = intent["workflow"]
    mode_name = intent["mode"]
    
    wf = WORKFLOWS.get(wf_name, {})
    
    plan = {
        "metadata": {
            "generated_at": None,  # Filled by caller
            "input": user_input[:200],
            "intent": intent
        },
        "route": {
            "workflow": wf_name,
            "mode": mode_name,
            "skill": wf.get("skill", wf_name),
            "description": wf.get("description", ""),
            "mode_config": wf.get("modes", {}).get(mode_name, {})
        }
    }
    
    # Add pipeline stages if applicable
    if wf_name == "academic-pipeline":
        plan["pipeline"] = {
            "total_stages": len(wf["stages"]),
            "stages": wf["stages"],
            "estimated_turns": len(wf["stages"]) * 3,
            "requires_user_checkpoints": [
                s["id"] for s in wf["stages"]
                if s.get("name") in ["RESEARCH", "WRITE", "REVIEW", "REVISE", "RE-REVISE", "FINALIZE", "PROCESS_SUMMARY"]
            ],
            "mandatory_gates": ["2.5", "4.5"]
        }
    
    # Add execution hints
    plan["execution"] = {
        "phases": wf.get("modes", {}).get(mode_name, {}).get("phases", []),
        "agent_sequence": wf.get("modes", {}).get(mode_name, {}).get("agents", []),
        "checkpoints": wf.get("modes", {}).get(mode_name, {}).get("gates", []),
        "estimated_token_budget": _estimate_tokens(wf_name, mode_name),
        "parallelizable": wf_name == "academic-paper-reviewer" and mode_name == "full",
        "parallel_agents": _get_parallel_agents(wf_name, mode_name)
    }
    
    return plan


def _estimate_tokens(workflow: str, mode: str) -> Dict[str, int]:
    """Rough token estimates for planning purposes."""
    estimates = {
        ("deep-research", "full"): {"input": 50000, "output": 20000},
        ("deep-research", "quick"): {"input": 15000, "output": 5000},
        ("deep-research", "systematic-review"): {"input": 100000, "output": 40000},
        ("academic-paper", "full"): {"input": 80000, "output": 30000},
        ("academic-paper", "plan"): {"input": 30000, "output": 10000},
        ("academic-paper-reviewer", "full"): {"input": 60000, "output": 25000},
        ("academic-paper-reviewer", "quick"): {"input": 10000, "output": 5000},
        ("academic-pipeline", "full"): {"input": 200000, "output": 100000},
    }
    return estimates.get((workflow, mode), {"input": 20000, "output": 10000})


def _get_parallel_agents(workflow: str, mode: str) -> List[Dict]:
    """Identify agents that can run in parallel."""
    parallel_groups = {
        ("academic-paper-reviewer", "full"): [
            {"group": "reviewers", "agents": [
                "eic_agent", "methodology_reviewer_agent",
                "domain_reviewer_agent", "perspective_reviewer_agent",
                "devils_advocate_reviewer_agent"
            ]}
        ],
        ("deep-research", "full"): [
            {"group": "review_panel", "agents": [
                "editor_in_chief_agent", "ethics_review_agent", "devils_advocate_agent"
            ]}
        ],
        ("academic-paper", "full"): [
            {"group": "phase5", "agents": [
                "citation_compliance_agent", "abstract_bilingual_agent"
            ]}
        ]
    }
    return parallel_groups.get((workflow, mode), [])


# ──────────────────────────────────────────────────────────
# CLI Interface
# ──────────────────────────────────────────────────────────

def main():
    import argparse
    from datetime import datetime, timezone, timedelta
    
    parser = argparse.ArgumentParser(description="Academic Pipeline Full-Runtime Planner")
    parser.add_argument("input", nargs="*", help="User input text")
    parser.add_argument("--json", action="store_true", help="Output JSON only")
    parser.add_argument("--spawn-plan", action="store_true", 
                       help="Output Agent spawn plan (reads agent_teams.json)")
    parser.add_argument("--context", type=str, help="Optional JSON context string")
    args = parser.parse_args()
    
    user_input = " ".join(args.input) if args.input else sys.stdin.read().strip()
    if not user_input:
        print(json.dumps({"error": "no input provided"}, ensure_ascii=False, indent=2))
        sys.exit(1)
    
    context = json.loads(args.context) if args.context else None
    plan = generate_route_plan(user_input, context)
    
    tz = timezone(timedelta(hours=8))
    plan["metadata"]["generated_at"] = datetime.now(tz).isoformat()
    
    if args.json:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
    elif args.spawn_plan:
        _print_spawn_plan(plan)
    else:
        _print_pretty(plan)


def _print_pretty(plan: Dict):
    """Human-readable route plan output."""
    r = plan["route"]
    e = plan["execution"]
    
    print(f"╔══════════════════════════════════════════╗")
    print(f"║  Academic Pipeline Route Plan           ║")
    print(f"╠══════════════════════════════════════════╣")
    print(f"║ Workflow : {r['workflow']:<30} ║")
    print(f"║ Mode     : {r['mode']:<30} ║")
    print(f"║ Skill    : {r['skill']:<30} ║")
    if e["checkpoints"]:
        print(f"║ Gates    : {', '.join(e['checkpoints'][:3]):<30} ║")
    print(f"╠══════════════════════════════════════════╣")
    print(f"║ Agent Sequence ({len(e['agent_sequence'])} agents):           ║")
    for i, agent in enumerate(e["agent_sequence"][:10]):
        print(f"║  {i+1}. {agent:<35} ║")
    if len(e["agent_sequence"]) > 10:
        print(f"║  ... ({len(e['agent_sequence'])-10} more)       ║")
    print(f"╠══════════════════════════════════════════╣")
    tok = e["estimated_token_budget"]
    print(f"║ Est. Tokens: in={tok['input']:>6} out={tok['output']:>6} ║")
    print(f"╠══════════════════════════════════════════╣")
    if plan.get("pipeline"):
        p = plan["pipeline"]
        print(f"║ Pipeline : {p['total_stages']} stages              ║")
        print(f"║ 🔒 Gates : {', '.join(p['mandatory_gates']):<30} ║")
    if e.get("parallelizable"):
        for group in e["parallel_agents"]:
            print(f"║ ∥ parallel: {', '.join(group['agents'][:3]):<30} ║")
    print(f"╚══════════════════════════════════════════╝")


def _print_spawn_plan(plan: Dict):
    """Generate Agent spawn instructions from agent_teams.json."""
    import os, sys
    # Force UTF-8 for Windows cmd compatibility
    if sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8', errors='replace') if hasattr(sys.stdout, 'reconfigure') else None
    
    team_key = f"{plan['route']['workflow']}:{plan['route']['mode']}"
    
    # Load agent teams
    teams_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_teams.json")
    with open(teams_path, 'r', encoding='utf-8') as f:
        teams = json.load(f)
    
    team = teams["teams"].get(team_key, {})
    if not team:
        print(f"Error: No agent team template for {team_key}")
        return
    
    agents = team.get("agents", [])
    stages = team.get("stages", [])
    
    print(f"\n{'='*60}")
    print(f"  Agent Spawn Plan -- {team_key}")
    print(f"{'='*60}")
    
    if stages:
        # Pipeline mode
        for stage in stages:
            sid = stage["stage"]
            sname = stage["name"]
            print(f"\n  [STAGE {sid}] {sname}")
            if "team" in stage:
                print(f"      -> Load '{stage['team']}' agent team")
            if "hook" in stage:
                print(f"      -> Run: {stage['hook']}")
            if "gate" in stage:
                print(f"      -> Gate: {stage['gate']}")
            if "condition" in stage:
                print(f"      -> Condition: {stage['condition']}")
            if "hard_cap" in stage:
                print(f"      -> Hard cap: {stage['hard_cap']}")
    else:
        # Agent mode
        phases = {}
        for a in agents:
            p = a.get("phase", "default")
            if p not in phases:
                phases[p] = []
            phases[p].append(a)
        
        for phase, phase_agents in phases.items():
            parallel = [a for a in phase_agents if a.get("parallel")]
            sequential = [a for a in phase_agents if not a.get("parallel")]
            
            print(f"\n  === Phase: {phase} ===")
            
            if parallel:
                print(f"\n  [PARALLEL] (spawn {len(parallel)} agents simultaneously):")
                for a in parallel:
                    print(f"    Agent: {a['id']}")
                    print(f"    Role:  {a['role']}")
                    if a.get("gate"):
                        print(f"    GATE:  {a['gate']}")
                    print()
                print(f"  [Agent Tool Instructions:]")
                print(f"  Use Agent tool to spawn {len(parallel)} sub-agents in parallel")
            
            for a in sequential:
                print(f"\n  Agent: {a['id']}")
                print(f"    Role:  {a['role']}")
                if a.get("tools"):
                    print(f"    Tools: {', '.join(a['tools'])}")
                if a.get("gate"):
                    print(f"    GATE:  {a['gate']}")
                if a.get("condition"):
                    print(f"    Condition: {a['condition']}")
                if a.get("max_rounds"):
                    print(f"    Max rounds: {a['max_rounds']}")


if __name__ == "__main__":
    main()
