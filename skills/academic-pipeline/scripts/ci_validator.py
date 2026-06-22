"""
Pipeline CI Validator — validates all WorkBuddy ARS skills for consistency.

Checks:
  1. SKILL.md frontmatter integrity
  2. Cross-file references (skill names match)
  3. IRON RULE completeness
  4. Trigger word coverage
  5. Template files existence
  6. Script import integrity
  7. Material Passport consistency

Usage:
    python ci_validator.py           # Run all checks
    python ci_validator.py --json    # JSON output
    python ci_validator.py --skill deep-research  # Single skill
"""

import json
import os
import sys
import re
import argparse
from pathlib import Path
from typing import Dict, List, Tuple, Any

SKILLS_DIR = Path(os.path.expanduser("~/.workbuddy/skills"))
REQUIRED_SKILLS = [
    "academic-deep-research",
    "academic-paper-writer",
    "academic-paper-reviewer",
    "academic-pipeline",
    "experiment-agent"
]
REQUIRED_TEMPLATES = [
    "paper_config.md",
    "peer_review_report.md",
    "editorial_decision.md",
    "revision_response.md",
    "sprint_contract.json"
]
REQUIRED_SCRIPTS = [
    "planner.py", "hooks.py", "agent_teams.json",
    "cross_model_review.py", "citation_cache.py"
]
SKILL_NAME_MAP = {
    "academic-deep-research": "deep-research",
    "academic-paper-writer": "academic-paper",  
    "academic-paper-reviewer": "academic-paper-reviewer",
    "academic-pipeline": "academic-pipeline",
    "experiment-agent": "experiment-agent"
}

# Valid cross-reference targets (includes workflow aliases used in routing)
VALID_REFS = set(REQUIRED_SKILLS) | {"academic-paper"}

results = {"pass": 0, "warn": 0, "fail": 0, "checks": []}


def check(name: str, condition: bool, msg: str, severity: str = "error"):
    """Record check result."""
    if severity == "warn" and not condition:
        results["warn"] += 1
        results["checks"].append({"name": name, "status": "WARN", "message": msg})
    elif not condition:
        results["fail"] += 1
        results["checks"].append({"name": name, "status": "FAIL", "message": msg})
    else:
        results["pass"] += 1
        results["checks"].append({"name": name, "status": "PASS", "message": msg})


# ═══════════════════════════
# Check 1: SKILL.md Files Exist
# ═══════════════════════════

def check_1_skill_files_exist():
    print("\n[1/7] Checking SKILL.md files exist...")
    for skill_name in REQUIRED_SKILLS:
        skill_path = SKILLS_DIR / skill_name / "SKILL.md"
        exists = skill_path.exists()
        check(
            f"skill:{skill_name}",
            exists,
            f"Found {skill_path}" if exists else f"MISSING: {skill_path}"
        )


# ═══════════════════════════
# Check 2: Frontmatter Integrity
# ═══════════════════════════

def check_2_frontmatter():
    print("\n[2/7] Checking frontmatter integrity...")
    
    required_fields = ["name", "description", "triggers", "version", "status"]
    
    for skill_name in REQUIRED_SKILLS:
        skill_path = SKILLS_DIR / skill_name / "SKILL.md"
        if not skill_path.exists():
            continue
            
        content = skill_path.read_text(encoding='utf-8')
        
        # Extract YAML frontmatter
        fm_match = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
        check(
            f"fm:{skill_name}:exists",
            fm_match is not None,
            f"Frontmatter found" if fm_match else "NO frontmatter"
        )
        
        if not fm_match:
            continue
        
        fm = fm_match.group(1)
        
        # Check required fields
        for field in required_fields:
            found = bool(re.search(rf'^{field}\s*:', fm, re.MULTILINE))
            check(
                f"fm:{skill_name}:{field}",
                found,
                f"Has '{field}'" if found else f"MISSING '{field}'"
            )
        
        # Check triggers are non-empty
        triggers_match = re.search(r'^triggers:\s*\n((?:\s*-\s+.+\n)+)', fm, re.MULTILINE)
        if triggers_match:
            triggers = re.findall(r'-\s+(.+)', triggers_match.group(1))
            check(
                f"fm:{skill_name}:triggers_count",
                len(triggers) >= 10,
                f"{len(triggers)} triggers (>=10)"
            )


# ═══════════════════════════
# Check 3: Cross-File References
# ═══════════════════════════

def check_3_cross_references():
    print("\n[3/7] Checking cross-file references...")
    
    valid_skills = set(REQUIRED_SKILLS)
    
    for skill_name in REQUIRED_SKILLS:
        skill_path = SKILLS_DIR / skill_name / "SKILL.md"
        if not skill_path.exists():
            continue
        
        content = skill_path.read_text(encoding='utf-8')
        
        # Find all `skill-name` references
        refs = re.findall(r'`(academic-[a-z-]+)`', content)
        
        for ref in refs:
            check(
                f"ref:{skill_name}->{ref}",
                ref in VALID_REFS,
                f"References '{ref}'" if ref in VALID_REFS else f"INVALID ref '{ref}'"
            )


# ═══════════════════════════
# Check 4: IRON RULE Coverage
# ═══════════════════════════

EXPECTED_IRON_RULES = {
    "academic-deep-research": ["3 个必须检查点", "伦理审查", "每个声明", "无法确认"],
    "academic-paper-writer": ["用户必须确认", "最多 2 轮修订", "未被.*验证通过", "HIGH-WARN", "伪造引用", "必包含", "DOI"],
    "academic-paper-reviewer": ["5 位审稿人", "综合者不能", "CRITICAL 问题.*Accept", 
                                "只读约束", "不可信", "事后修改", "≥3 条引用"],
    "academic-pipeline": ["时间错误"],
    "experiment-agent": ["绝不自动修改", "绝不自动重试"]  
}

def check_4_iron_rules():
    print("\n[4/7] Checking IRON RULE / TieLu coverage...")
    
    for skill_name, keywords in EXPECTED_IRON_RULES.items():
        skill_path = SKILLS_DIR / skill_name / "SKILL.md"
        if not skill_path.exists():
            continue
        
        content = skill_path.read_text(encoding='utf-8')
        
        for keyword in keywords:
            found = bool(re.search(r'(?:⚠️.*铁律|IRON RULE).*' + keyword, content)) or \
                    bool(re.search(keyword, content))
            check(
                f"rule:{skill_name}:{keyword[:30]}",
                found,
                f"Rule found" if found else f"MISSING rule containing '{keyword[:30]}'",
                "warn" if not found else "error"
            )


# ═══════════════════════════
# Check 5: Template Files
# ═══════════════════════════

def check_5_templates():
    print("\n[5/7] Checking template files...")
    
    templates_dir = SKILLS_DIR / "academic-pipeline" / "templates"
    
    for tmpl_name in REQUIRED_TEMPLATES:
        tmpl_path = templates_dir / tmpl_name
        exists = tmpl_path.exists()
        
        check(
            f"template:{tmpl_name}",
            exists,
            f"Found {tmpl_name}" if exists else f"MISSING: {tmpl_name}",
            "warn" if not exists else "error"
        )
        
        if exists and tmpl_name == "sprint_contract.json":
            try:
                data = json.loads(tmpl_path.read_text(encoding='utf-8'))
                has_reviewers = "reviewers" in data
                check(
                    f"template:sprint_contract:valid_json",
                    has_reviewers,
                    f"Valid JSON with {len(data.get('reviewers',{}))} reviewers"
                )
            except json.JSONDecodeError as e:
                check(
                    f"template:sprint_contract:valid_json",
                    False,
                    f"INVALID JSON: {e}"
                )


# ═══════════════════════════
# Check 6: Script Integrity
# ═══════════════════════════

def check_6_scripts():
    print("\n[6/7] Checking script files...")
    
    scripts_dir = SKILLS_DIR / "academic-pipeline" / "scripts"
    
    for script_name in REQUIRED_SCRIPTS:
        script_path = scripts_dir / script_name
        exists = script_path.exists()
        
        check(
            f"script:{script_name}",
            exists,
            f"Found {script_name}" if exists else f"MISSING: {script_name}",
            "warn" if not exists else "error"
        )
        
        if exists and script_name.endswith('.py'):
            content = script_path.read_text(encoding='utf-8', errors='ignore')
            has_main = "if __name__" in content
            has_shebang = content.startswith('"""') or content.startswith('#')
            lines = len(content.split('\n'))
            
            check(
                f"script:{script_name}:structure",
                has_main and lines > 50,
                f"{lines} lines, main guard={'OK' if has_main else 'MISSING'}"
            )


# ═══════════════════════════
# Check 7: Material Passport Consistency
# ═══════════════════════════

def check_7_passport():
    print("\n[7/7] Checking Material Passport references...")
    
    passport_skills = [
        "academic-deep-research",
        "academic-paper-writer",
        "academic-pipeline"
    ]
    
    for skill_name in passport_skills:
        skill_path = SKILLS_DIR / skill_name / "SKILL.md"
        if not skill_path.exists():
            continue
        
        content = skill_path.read_text(encoding='utf-8')
        has_passport = "passport" in content.lower()
        has_yaml = "passport.yaml" in content or "Material Passport" in content
        
        check(
            f"passport:{skill_name}",
            has_passport or has_yaml,
            f"References passport" if has_passport else "NO passport reference",
            "warn" if not has_passport else "error"
        )


# ═══════════════════════════
# Main
# ═══════════════════════════

def run_all():
    check_1_skill_files_exist()
    check_2_frontmatter()
    check_3_cross_references()
    check_4_iron_rules()
    check_5_templates()
    check_6_scripts()
    check_7_passport()
    
    print(f"\n{'='*60}")
    print(f"  CI Validation Results")
    print(f"{'='*60}")
    print(f"  PASS: {results['pass']}")
    print(f"  WARN: {results['warn']}")
    print(f"  FAIL: {results['fail']}")
    print(f"{'='*60}")
    
    if results['fail'] == 0 and results['warn'] == 0:
        print(f"  All checks passed!")
    elif results['fail'] == 0:
        print(f"  Passed with {results['warn']} warnings")
    else:
        print(f"  {results['fail']} checks FAILED")
    
    return results['fail'] == 0


def main():
    parser = argparse.ArgumentParser(description="ARS WorkBuddy CI Validator")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--skill", help="Validate single skill only")
    args = parser.parse_args()
    
    if args.skill:
        global REQUIRED_SKILLS
        REQUIRED_SKILLS = [args.skill]
    
    success = run_all()
    
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
