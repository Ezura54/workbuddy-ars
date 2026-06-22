"""
Cross-Model Multi-Perspective Review Engine

Simulates multi-model review by applying distinct reviewer profiles
with different cognitive biases, skepticism levels, and focus areas.

Optionally supports external API review via:
  export ANTHROPIC_API_KEY=sk-ant-...    # Claude external review
  export OPENAI_API_KEY=sk-...           # GPT external review  

Usage:
    python cross_model_review.py "论文内容" --profiles all
    python cross_model_review.py paper.md --profiles standard
    python cross_model_review.py paper.md --external  # API mode
"""

import json
import os
import sys
import hashlib
import argparse
from typing import Dict, List, Any, Optional
from datetime import datetime, timezone, timedelta


# ═══════════════════════════════════════════════
# Reviewer Profiles — Distinct AI "Personalities"
# ═══════════════════════════════════════════════

REVIEWER_PROFILES = {
    "standard_strict": {
        "name": "Strict Methodologist",
        "model_persona": "claude-opus",
        "traits": {
            "skepticism": 0.9,
            "methodology_focus": 0.95,
            "leniency": 0.3,
            "detail_orientation": 0.9,
            "innovation_tolerance": 0.5
        },
        "focus_areas": ["statistical validity", "experimental design", "reproducibility", "effect sizes"],
        "common_critiques": [
            "样本量是否足够？",
            "是否报告了效应量和置信区间？",
            "p-hacking 风险是否存在？",
            "是否控制了混淆变量？"
        ],
        "decision_tendency": "偏向 Major Revision 或 Reject",
        "prompt_prefix": """You are a strict methodological reviewer for a top-tier journal.
Your primary concern is statistical rigor and experimental design.
Be skeptical of small samples, missing effect sizes, and unadjusted p-values.
Score harshly on methodology (max 6/10 for average papers)."""
    },
    "domain_expert": {
        "name": "Domain Expert",
        "model_persona": "gpt-4",
        "traits": {
            "skepticism": 0.5,
            "methodology_focus": 0.4,
            "leniency": 0.7,
            "detail_orientation": 0.7,
            "innovation_tolerance": 0.8
        },
        "focus_areas": ["literature coverage", "theoretical contribution", "domain relevance", "novelty"],
        "common_critiques": [
            "是否遗漏了关键文献？",
            "理论框架是否与领域最新进展一致？",
            "贡献是否增量性（incremental）？",
            "是否与领域实践相关？"
        ],
        "decision_tendency": "偏向 Minor Revision",
        "prompt_prefix": """You are a domain expert reviewer who deeply understands the field.
Focus on whether the paper engages with the right literature and makes a real contribution.
Be constructive — suggest specific references and theoretical connections.
Score generously on domain relevance if the paper is well-grounded."""
    },
    "devils_advocate": {
        "name": "Devil's Advocate",
        "model_persona": "claude-sonnet",
        "traits": {
            "skepticism": 1.0,
            "methodology_focus": 0.6,
            "leniency": 0.0,
            "detail_orientation": 0.8,
            "innovation_tolerance": 0.2
        },
        "focus_areas": ["core argument", "logical fallacies", "alternative explanations", "hidden assumptions"],
        "common_critiques": [
            "核心论点是否有反例？",
            "是否存在确认偏误？",
            "是否有更简单的替代解释？",
            "过度泛化了吗？",
            "因果关系是否成立？",
            "遗漏了哪些利益相关者视角？"
        ],
        "decision_tendency": "总是提出 CRITICAL 问题",
        "prompt_prefix": """You are the Devil's Advocate reviewer. Your job is to attack the paper's core arguments.
Find the STRONGEST counter-argument. Detect logical fallacies, cherry-picking, and confirmation bias.
Propose alternative explanations the authors ignored.
Do NOT be nice. Do NOT concede easily. CRITICAL issues are expected."""
    },
    "cross_disciplinary": {
        "name": "Cross-Disciplinary Perspective",
        "model_persona": "gemini-pro",
        "traits": {
            "skepticism": 0.6,
            "methodology_focus": 0.3,
            "leniency": 0.6,
            "detail_orientation": 0.5,
            "innovation_tolerance": 0.9
        },
        "focus_areas": ["interdisciplinary connections", "practical impact", "policy implications", "societal relevance"],
        "common_critiques": [
            "是否可以从其他学科视角审视？",
            "实践意义是否充分论证？",
            "政策建议是否有证据支撑？",
            "社会影响是否被考虑？",
            "是否忽略了伦理维度？"
        ],
        "decision_tendency": "偏向 Accept 或 Minor Revision",
        "prompt_prefix": """You are a cross-disciplinary reviewer who bridges fields.
Look for connections the authors missed — what would a sociologist/economist/philosopher say?
Evaluate practical impact and policy implications.
Be optimistic about interdisciplinary potential but demand rigor in cross-field claims."""
    }
}

# Profile combinations for different review modes
PROFILE_COMBOS = {
    "all": ["standard_strict", "domain_expert", "devils_advocate", "cross_disciplinary"],
    "standard": ["standard_strict", "domain_expert", "devils_advocate"],
    "quick": ["standard_strict", "domain_expert"],
    "tough": ["standard_strict", "devils_advocate"],
    "balanced": ["domain_expert", "cross_disciplinary"],
}


# ═══════════════════════════════════════════════
# Cross-Model Review Engine
# ═══════════════════════════════════════════════

def generate_review_brief(paper_content: str, profile: Dict) -> Dict:
    """Generate a review brief for a specific reviewer profile.
    
    In WorkBuddy, this returns the structured review instruction
    that should be passed to the Agent tool for actual execution.
    """
    brief = {
        "reviewer": profile["name"],
        "model_persona": profile["model_persona"],
        "traits": profile["traits"],
        "focus_areas": profile["focus_areas"],
        "critique_checklist": profile["common_critiques"],
        "decision_tendency": profile["decision_tendency"],
        "prompt": _build_review_prompt(paper_content, profile),
        "cross_model_metadata": {
            "profile_hash": hashlib.sha256(
                json.dumps(profile, sort_keys=True).encode()
            ).hexdigest()[:12],
            "generated_at": datetime.now(timezone(timedelta(hours=8))).isoformat(),
            "expected_duration": "3-5 minutes per reviewer"
        }
    }
    return brief


def _build_review_prompt(paper_content: str, profile: Dict) -> str:
    """Build the full review prompt for the profile."""
    return f"""{profile['prompt_prefix']}

## Paper to Review

{paper_content[:8000]}

## Review Instructions

Please review the paper focusing on these areas:
{chr(10).join(f'- {area}' for area in profile['focus_areas'])}

For each area, provide:
1. Strength (what works well)
2. Weakness (what needs improvement)
3. Specific suggestion (actionable fix)
4. Severity (CRITICAL / MAJOR / MINOR)

Also check these specific issues:
{chr(10).join(f'- {c}' for c in profile['common_critiques'])}

Scoring (0-100 per dimension):
- Originality: /20
- Methodological Rigor: /25
- Evidence Sufficiency: /25
- Argumentation Coherence: /15
- Writing Quality: /15

Your decision tendency: {profile['decision_tendency']}
"""


def run_cross_model_review(paper_content: str, profile_combo: str = "standard",
                          external_apis: bool = False) -> Dict:
    """Run cross-model review with selected profile combination.
    
    Returns structured review plan that can be executed via Agent tool.
    """
    profiles = PROFILE_COMBOS.get(profile_combo, PROFILE_COMBOS["standard"])
    
    review_plan = {
        "metadata": {
            "combo": profile_combo,
            "num_reviewers": len(profiles),
            "external_api_mode": external_apis,
            "generated_at": datetime.now(timezone(timedelta(hours=8))).isoformat(),
            "paper_hash": hashlib.sha256(paper_content.encode()).hexdigest()[:16]
        },
        "reviewers": [],
        "cross_validation": {
            "consensus_required": min(len(profiles), 3),
            "score_aggregation": "median_with_outlier_removal",
            "bias_detection": {
                "enabled": True,
                "checks": [
                    "inter-reviewer score variance > 15 points triggers re-evaluation",
                    "all reviewers scoring identically triggers sycophancy check",
                    "devil's advocate CRITICAL overrides other reviewers' Accept"
                ]
            }
        },
        "execution_plan": []
    }
    
    for profile_key in profiles:
        profile = REVIEWER_PROFILES[profile_key]
        brief = generate_review_brief(paper_content, profile)
        review_plan["reviewers"].append(brief)
        
        # Build execution instruction for Agent tool
        review_plan["execution_plan"].append({
            "agent_id": f"cross_model_{profile_key}",
            "profile": profile_key,
            "model_persona": profile["model_persona"],
            "instruction": f"Review the paper from the perspective of: {profile['name']}",
            "prompt_summary": profile["prompt_prefix"][:200] + "...",
            "focus": profile["focus_areas"],
            "expected_severity": profile["traits"]["skepticism"],
            "can_delegate": True  # Use WorkBuddy Agent tool
        })
    
    return review_plan


# ═══════════════════════════════════════════════
# External API Support (optional)
# ═══════════════════════════════════════════════

def check_external_api_availability() -> Dict[str, bool]:
    """Check which external APIs are configured."""
    return {
        "claude": bool(os.environ.get("ANTHROPIC_API_KEY")),
        "openai": bool(os.environ.get("OPENAI_API_KEY")),
        "openai_installed": _check_module("openai"),
        "anthropic_installed": _check_module("anthropic")
    }


def call_external_review(paper_content: str, profile: Dict, api: str = "claude") -> Optional[Dict]:
    """Call external API for review (requires API key).
    
    Supports: 'claude' (Anthropic), 'openai' (GPT-4)
    """
    api_status = check_external_api_availability()
    
    if api == "claude" and api_status["claude"]:
        return _call_claude_api(paper_content, profile)
    elif api == "openai" and api_status["openai"]:
        return _call_openai_api(paper_content, profile)
    else:
        return {
            "error": f"API not available for {api}",
            "available": api_status,
            "fallback": "Use WorkBuddy Agent tool with profile prompt instead"
        }


def _call_claude_api(paper_content: str, profile: Dict) -> Dict:
    """Call Anthropic Claude API."""
    import anthropic
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    
    prompt = _build_review_prompt(paper_content, profile)
    response = client.messages.create(
        model="claude-opus-4-20250514",
        max_tokens=4000,
        temperature=0.3,
        system=profile["prompt_prefix"],
        messages=[{"role": "user", "content": prompt}]
    )
    
    return {
        "api": "anthropic",
        "model": "claude-opus-4",
        "reviewer": profile["name"],
        "content": response.content[0].text,
        "usage": {
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens
        }
    }


def _call_openai_api(paper_content: str, profile: Dict) -> Dict:
    """Call OpenAI GPT-4 API."""
    import openai
    client = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    
    prompt = _build_review_prompt(paper_content, profile)
    response = client.chat.completions.create(
        model="gpt-4-turbo",
        messages=[
            {"role": "system", "content": profile["prompt_prefix"]},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_tokens=4000
    )
    
    return {
        "api": "openai",
        "model": "gpt-4-turbo",
        "reviewer": profile["name"],
        "content": response.choices[0].message.content,
        "usage": {
            "input_tokens": response.usage.prompt_tokens,
            "output_tokens": response.usage.completion_tokens
        }
    }


def _check_module(name: str) -> bool:
    """Check if Python module is installed."""
    try:
        __import__(name)
        return True
    except ImportError:
        return False


# ═══════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Cross-Model Multi-Perspective Review Engine")
    parser.add_argument("paper", help="Paper content or path to .md/.txt file")
    parser.add_argument("--profiles", choices=["all", "standard", "quick", "tough", "balanced"],
                       default="standard", help="Reviewer profile combination")
    parser.add_argument("--external", action="store_true", 
                       help="Use external APIs (requires API keys)")
    parser.add_argument("--api", choices=["claude", "openai"], default="claude",
                       help="External API provider")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--agent-plan", action="store_true",
                       help="Output Agent tool execution plan only")
    args = parser.parse_args()
    
    # Read paper
    paper_content = args.paper
    if os.path.exists(args.paper):
        with open(args.paper, 'r', encoding='utf-8') as f:
            paper_content = f.read()
    
    # External API mode check
    if args.external:
        api_status = check_external_api_availability()
        if not any(api_status.values()):
            print("ERROR: No external API keys configured.")
            print("Set ANTHROPIC_API_KEY or OPENAI_API_KEY environment variable.")
            print("Falling back to Agent tool review plan mode.")
        else:
            print(f"External APIs available: {json.dumps(api_status, indent=2)}")
    
    # Generate review plan
    plan = run_cross_model_review(paper_content, args.profiles, args.external)
    
    if args.agent_plan:
        print_json = args.json
        output = _format_agent_plan(plan)
        if print_json:
            print(json.dumps(output, ensure_ascii=False, indent=2))
        else:
            print(output)
    elif args.json:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
    else:
        _print_review_plan(plan)


def _format_agent_plan(plan: Dict) -> str:
    """Format output as WorkBuddy Agent tool execution plan."""
    lines = []
    lines.append(f"\n{'='*60}")
    lines.append(f"  Cross-Model Review — Agent Execution Plan")
    lines.append(f"  Profiles: {plan['metadata']['combo']} ({plan['metadata']['num_reviewers']} reviewers)")
    lines.append(f"{'='*60}")
    
    for i, ep in enumerate(plan["execution_plan"], 1):
        lines.append(f"\n  [{i}/{plan['metadata']['num_reviewers']}] {ep['profile']}")
        lines.append(f"  Model Persona: {ep['model_persona']}")
        lines.append(f"  Skepticism: {ep['expected_severity']:.1f}")
        lines.append(f"  Focus: {', '.join(ep['focus'][:3])}")
        lines.append(f"  Instruction: {ep['instruction']}")
    
    lines.append(f"\n  [Execution Instructions]")
    lines.append(f"  Use WorkBuddy Agent tool to spawn {plan['metadata']['num_reviewers']} sub-agents.")
    lines.append(f"  Each sub-agent receives the profile-specific review prompt.")
    lines.append(f"  After all reviews complete, run consensus check:")
    lines.append(f"    - Score variance > 15 points between any two reviewers → flag")
    lines.append(f"    - All identical scores → sycophancy warning")
    lines.append(f"    - Devil's advocate CRITICAL → cannot be Accept")
    
    return '\n'.join(lines)


def _print_review_plan(plan: Dict):
    """Human-readable review plan."""
    print(f"\n{'='*70}")
    print(f"  Cross-Model Review Plan — {plan['metadata']['combo']}")
    print(f"  Reviewers: {plan['metadata']['num_reviewers']}")
    print(f"  Paper Hash: {plan['metadata']['paper_hash']}")
    print(f"{'='*70}")
    
    for i, reviewer in enumerate(plan["reviewers"], 1):
        print(f"\n  ┌─ Reviewer {i}: {reviewer['reviewer']}")
        print(f"  │  Persona: {reviewer['model_persona']}")
        print(f"  │  Skepticism: {reviewer['traits']['skepticism']:.0%}")
        print(f"  │  Leniency:   {reviewer['traits']['leniency']:.0%}")
        print(f"  │  Focus: {', '.join(reviewer['focus_areas'][:3])}")
        print(f"  │  Tendency: {reviewer['decision_tendency']}")
        print(f"  └─ Profile Hash: {reviewer['cross_model_metadata']['profile_hash']}")
    
    # Cross-validation
    cv = plan["cross_validation"]
    print(f"\n  {'='*70}")
    print(f"  Cross-Validation Rules:")
    print(f"  - Consensus threshold: {cv['consensus_required']} reviewers")
    print(f"  - Score aggregation: {cv['score_aggregation']}")
    for check in cv["bias_detection"]["checks"]:
        print(f"  - {check}")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
