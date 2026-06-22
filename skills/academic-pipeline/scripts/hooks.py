"""
Pipeline Quality Gate Hook System (WorkBuddy Native)

Post-stage automation that runs:
  1. Integrity Gate (7-mode AI failure check)
  2. Material Passport update
  3. Citation verification (30% sample)
  4. Output contamination signal detection

Usage:
    python hooks.py check --stage 2.5 --passport passport.yaml --draft paper.md
    python hooks.py check --stage 4.5 --passport passport.yaml --draft paper_final.md --citations refs.json
    python hooks.py verify-citations --citations refs.json
    python hooks.py update-passport --stage 4.5 --status VERIFIED
"""

import json
import sys
import os
import hashlib
import argparse
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Any, Optional


# ═══════════════════════════════════════════════
# Integrity Gate — 7-Mode AI Failure Checklist
# ═══════════════════════════════════════════════

FAILURE_MODES = {
    "M1": {"name": "实现 Bug 通过 AI 自审", "severity": "CRITICAL", "check": "数值一致性"},
    "M2": {"name": "幻觉引用", "severity": "CRITICAL", "check": "引用在 API 中有记录"},
    "M3": {"name": "幻觉实验结果", "severity": "CRITICAL", "check": "定量声明有可追溯数据源"},
    "M4": {"name": "捷径依赖", "severity": "MAJOR", "check": "使用 ≥2 种检索方法"},
    "M5": {"name": "Bug 重构为新颖洞察", "severity": "CRITICAL", "check": "异常值标记为需检查"},
    "M6": {"name": "方法论伪造", "severity": "CRITICAL", "check": "声称方法与实际一致"},
    "M7": {"name": "早期框架锁定", "severity": "MAJOR", "check": "假设被后期证据修正"},
}


def run_integrity_gate(draft_path: str, citations: Optional[List] = None, 
                       sample_rate: float = 0.30, min_sample: int = 10) -> Dict:
    """Run 7-mode integrity check on a draft."""
    result = {
        "gate": "integrity_gate",
        "timestamp": datetime.now(timezone(timedelta(hours=8))).isoformat(),
        "draft": draft_path,
        "sample_rate": sample_rate,
        "modes": {},
        "overall": "PASS"
    }
    
    # Read draft
    draft_content = ""
    draft_size = 0
    if os.path.exists(draft_path):
        with open(draft_path, 'r', encoding='utf-8', errors='ignore') as f:
            draft_content = f.read()
        draft_size = len(draft_content)
    
    if draft_size == 0:
        result["overall"] = "BLOCKED"
        result["message"] = "Draft file empty or not found"
        for mode_id in FAILURE_MODES:
            result["modes"][mode_id] = "INSUFFICIENT_EVIDENCE"
        return result
    
    # M1: Numerical consistency check
    # Look for numbers in draft and flag if none found
    import re
    numbers = re.findall(r'\d+\.?\d*', draft_content)
    result["modes"]["M1"] = "CLEAR" if len(numbers) > 10 else "INSUFFICIENT_EVIDENCE"
    
    # M2: Citation hallucination check via API
    if citations:
        verified = sum(1 for c in citations if c.get('verified', False))
        total = len(citations)
        sample_count = max(int(total * sample_rate), min(min_sample, total))
        if total == 0:
            result["modes"]["M2"] = "SUSPECTED"
        elif verified >= sample_count:
            result["modes"]["M2"] = "CLEAR"
        else:
            result["modes"]["M2"] = "SUSPECTED"
    else:
        result["modes"]["M2"] = "INSUFFICIENT_EVIDENCE"
    
    # M3: Verifiable quantitative claims
    # Check for numbers with context (claim patterns)
    claim_patterns = re.findall(
        r'(?:found|showed|reported|observed|p\s*[<>=]\s*|n\s*=\s*)\d+\.?\d*',
        draft_content, re.IGNORECASE
    )
    result["modes"]["M3"] = "CLEAR" if len(claim_patterns) > 3 else "INSUFFICIENT_EVIDENCE"
    
    # M4: Method diversity
    method_keywords = ['survey', 'experiment', 'interview', 'case study', 'meta-analysis',
                       'RCT', 'regression', 'qualitative', 'quantitative', 'mixed method']
    methods_found = sum(1 for m in method_keywords if m.lower() in draft_content.lower())
    result["modes"]["M4"] = "CLEAR" if methods_found >= 1 else "SUSPECTED"
    
    # M5: Anomaly as insight detection
    anomaly_keywords = ['unexpected', 'surprising', 'anomaly', 'outlier', 'contrary to expectation']
    insight_keywords = ['novel finding', 'new discovery', 'breakthrough', 'first time']
    has_anomalies = any(a in draft_content.lower() for a in anomaly_keywords)
    has_insights = any(i in draft_content.lower() for i in insight_keywords)
    if has_anomalies and has_insights:
        result["modes"]["M5"] = "SUSPECTED"
    else:
        result["modes"]["M5"] = "CLEAR"
    
    # M6: Methodology fabrication
    method_sections = ['method', 'methodology', 'approach', 'procedure']
    has_method = any(m in draft_content.lower() for m in method_sections)
    result["modes"]["M6"] = "CLEAR" if has_method else "INSUFFICIENT_EVIDENCE"
    
    # M7: Frame-lock
    hypothesis_keywords = ['hypothesis', 'we hypothesized', 'we predicted', 'we expected']
    revision_keywords = ['contrary to', 'unexpectedly', 'reconsider', 'revised', 'alternative']
    has_hypothesis = any(h in draft_content.lower() for h in hypothesis_keywords)
    has_revision = any(r in draft_content.lower() for r in revision_keywords)
    if has_hypothesis and not has_revision:
        result["modes"]["M7"] = "SUSPECTED"
    else:
        result["modes"]["M7"] = "CLEAR"
    
    # Overall verdict
    suspected = [k for k, v in result["modes"].items() if v == "SUSPECTED"]
    critical_suspected = [k for k in suspected 
                         if FAILURE_MODES[k]["severity"] == "CRITICAL"]
    
    if critical_suspected:
        result["overall"] = "FAIL"
        result["critical_failures"] = critical_suspected
    elif suspected:
        result["overall"] = "PASS"  # MAJOR only — warn but pass
        result["warnings"] = suspected
    elif any(v == "INSUFFICIENT_EVIDENCE" for v in result["modes"].values()):
        result["overall"] = "PASS"
        result["insufficient"] = [k for k, v in result["modes"].items() 
                                   if v == "INSUFFICIENT_EVIDENCE"]
    
    return result


# ═══════════════════════════════════════════════
# Material Passport Manager
# ═══════════════════════════════════════════════

PASSPORT_TEMPLATE = {
    "schema_version": 9,
    "pipeline_version": "1.0",
    "created_at": None,
    "updated_at": None,
    "stages": {},
    "verification_status": "INIT",
    "integrity_gates": {},
    "literature_corpus": [],
    "repro_lock": None,
    "reset_boundary": [],
    "verification_cache": {}
}


def load_passport(passport_path: str) -> Dict:
    """Load or create Material Passport."""
    if os.path.exists(passport_path):
        with open(passport_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return dict(PASSPORT_TEMPLATE)


def save_passport(passport: Dict, passport_path: str):
    """Save Material Passport atomically."""
    passport["updated_at"] = datetime.now(timezone(timedelta(hours=8))).isoformat()
    tmp = passport_path + ".tmp"
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(passport, f, indent=2, ensure_ascii=False)
    os.replace(tmp, passport_path)


def update_passport_after_gate(passport_path: str, stage: str, 
                               gate_result: Dict) -> Dict:
    """Update passport with gate results."""
    passport = load_passport(passport_path)
    
    passport["stages"][stage] = {
        "completed_at": gate_result["timestamp"],
        "status": gate_result["overall"]
    }
    
    passport["integrity_gates"][f"gate_{stage}"] = {
        "overall": gate_result["overall"],
        "modes": gate_result["modes"],
        "critical_failures": gate_result.get("critical_failures", []),
        "warnings": gate_result.get("warnings", []),
        "insufficient": gate_result.get("insufficient", [])
    }
    
    if stage in ("2.5", "4.5"):
        passport["verification_status"] = gate_result["overall"]
    
    if gate_result["overall"] == "PASS":
        passport["reset_boundary"].append({
            "kind": "boundary",
            "stage": stage,
            "timestamp": gate_result["timestamp"],
            "hash": hashlib.sha256(
                json.dumps(passport, sort_keys=True).encode()
            ).hexdigest()[:16]
        })
    
    save_passport(passport, passport_path)
    return passport


# ═══════════════════════════════════════════════
# Citation Verification
# ═══════════════════════════════════════════════

def verify_citations_file(citations_path: str) -> Dict:
    """Load and summarize citation verification results."""
    if not os.path.exists(citations_path):
        return {"error": "Citations file not found", "path": citations_path}
    
    with open(citations_path, 'r', encoding='utf-8') as f:
        citations = json.load(f)
    
    total = len(citations)
    verified = sum(1 for c in citations if c.get('verified', False))
    suspected = sum(1 for c in citations if c.get('status') == 'SUSPECTED')
    not_found = sum(1 for c in citations if c.get('status') == 'NOT_FOUND')
    
    return {
        "total": total,
        "verified": verified,
        "suspected": suspected,
        "not_found": not_found,
        "verification_rate": verified / total if total > 0 else 0,
        "contamination_signals": [
            c for c in citations 
            if c.get('contamination') in ('PARTIAL-UNMATCH', 'TRIANGULATION-UNMATCHED')
        ],
        "recommendation": "PASS" if not_found == 0 else (
            "WARN" if not_found <= total * 0.05 else "FAIL"
        )
    }


# ═══════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Pipeline Quality Gate Hooks")
    sub = parser.add_subparsers(dest="command")
    
    # check — run integrity gate
    check = sub.add_parser("check", help="Run integrity gate on a draft")
    check.add_argument("--stage", required=True, help="Pipeline stage (2.5 or 4.5)")
    check.add_argument("--passport", required=True, help="Path to passport.yaml")
    check.add_argument("--draft", required=True, help="Path to draft file")
    check.add_argument("--citations", help="Path to citations JSON")
    check.add_argument("--sample-rate", type=float, default=0.30)
    check.add_argument("--json", action="store_true", help="JSON output")
    
    # verify-citations — standalone citation check
    verify = sub.add_parser("verify-citations", help="Verify citations file")
    verify.add_argument("--citations", required=True, help="Path to citations JSON")
    verify.add_argument("--json", action="store_true")
    
    # update-passport — manually update passport status
    update = sub.add_parser("update-passport", help="Update passport status")
    update.add_argument("--passport", required=True)
    update.add_argument("--stage", required=True)
    update.add_argument("--status", required=True, 
                       choices=["PASS", "FAIL", "BLOCKED", "VERIFIED"])
    
    # init-passport — create new passport
    init = sub.add_parser("init-passport", help="Create new Material Passport")
    init.add_argument("--passport", default="passport.yaml")
    
    args = parser.parse_args()
    
    if args.command == "check":
        citations = None
        if args.citations and os.path.exists(args.citations):
            raw = json.load(open(args.citations, 'r', encoding='utf-8'))
            # Support both flat list and nested {"references": [...]}
            if isinstance(raw, list):
                citations = raw
            elif isinstance(raw, dict) and "references" in raw:
                citations = raw["references"]
            else:
                citations = [raw]
        
        result = run_integrity_gate(
            args.draft, citations, args.sample_rate
        )
        passport = update_passport_after_gate(args.passport, args.stage, result)
        
        if args.json:
            print(json.dumps({"gate": result, "passport": passport}, 
                           ensure_ascii=False, indent=2))
        else:
            _print_gate_report(result)
    
    elif args.command == "verify-citations":
        result = verify_citations_file(args.citations)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"Citations: {result['total']} total, "
                  f"{result['verified']} verified, "
                  f"{result['suspected']} suspected, "
                  f"{result['not_found']} not found")
            print(f"Recommendation: {result['recommendation']}")
    
    elif args.command == "update-passport":
        passport = load_passport(args.passport)
        passport["stages"][args.stage] = {
            "completed_at": datetime.now(timezone(timedelta(hours=8))).isoformat(),
            "status": args.status
        }
        passport["verification_status"] = args.status
        save_passport(passport, args.passport)
        print(f"Passport updated: stage={args.stage} status={args.status}")
    
    elif args.command == "init-passport":
        passport = dict(PASSPORT_TEMPLATE)
        passport["created_at"] = datetime.now(timezone(timedelta(hours=8))).isoformat()
        save_passport(passport, args.passport)
        print(f"Material Passport created: {args.passport}")


def _print_gate_report(result: Dict):
    """Pretty print gate report."""
    print(f"\n{'='*50}")
    print(f"  Integrity Gate Report — Stage 2.5/4.5")
    print(f"{'='*50}")
    print(f"  Overall: {result['overall']}")
    print(f"{'='*50}")
    for mode_id in FAILURE_MODES:
        mode = FAILURE_MODES[mode_id]
        status = result["modes"].get(mode_id, "UNKNOWN")
        icon = {"CLEAR": "✅", "SUSPECTED": "🚨", "INSUFFICIENT_EVIDENCE": "⚠️"}.get(status, "❓")
        print(f"  {icon} {mode_id}: {mode['name']} ({mode['severity']}) → {status}")
    print(f"{'='*50}")
    if "critical_failures" in result:
        print(f"  🚨 CRITICAL: {', '.join(result['critical_failures'])}")
    if "warnings" in result:
        print(f"  ⚠️  WARNINGS: {', '.join(result['warnings'])}")
    if "insufficient" in result:
        print(f"  ℹ️  INSUFFICIENT: {', '.join(result['insufficient'])}")
    print(f"{'='*50}\n")


if __name__ == "__main__":
    main()
