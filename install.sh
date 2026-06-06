#!/usr/bin/env bash
# WorkBuddy ARS Installation Script
# Usage: bash install.sh [SESSION_ID]

set -e

SKILLS_DIR="${HOME}/.workbuddy/skills"
EXPERT_DIR="${HOME}/.workbuddy/plugins/marketplaces/my-experts/plugins"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "========== WorkBuddy ARS Installation =========="

# 1. Install Skills
echo ""
echo "[1/4] Installing Skills..."
for skill in academic-deep-research academic-paper-writer academic-paper-reviewer academic-pipeline experiment-agent; do
    if [ -d "${SCRIPT_DIR}/skills/${skill}" ]; then
        rm -rf "${SKILLS_DIR}/${skill}" 2>/dev/null || true
        cp -r "${SCRIPT_DIR}/skills/${skill}" "${SKILLS_DIR}/"
        echo "  OK: ${skill}"
    else
        echo "  SKIP: ${skill} not found"
    fi
done

# 2. Install Expert
echo ""
echo "[2/4] Installing Expert..."
EXPERT_SRC="${SCRIPT_DIR}/expert"
EXPERT_DST="${EXPERT_DIR}/academic-research-suite"
if [ -f "${EXPERT_SRC}/.codebuddy-plugin/plugin.json" ]; then
    rm -rf "${EXPERT_DST}" 2>/dev/null || true
    mkdir -p "${EXPERT_DST}"
    cp -r "${EXPERT_SRC}"/* "${EXPERT_DST}/"
    echo "  OK: academic-research-suite expert"
else
    echo "  SKIP: expert not found"
fi

# 3. Install Python dependencies
echo ""
echo "[3/4] Installing Python dependencies..."
pip install requests pyyaml 2>/dev/null || echo "  WARN: pip install failed, please install manually: pip install requests pyyaml"
echo "  OK: dependencies checked"

# 4. Install Pandoc + Tectonic (optional)
echo ""
echo "[4/4] Checking optional tools..."
which pandoc >/dev/null 2>&1 && echo "  OK: pandoc $(pandoc --version | head -1 | awk '{print $2}')" || echo "  INFO: pandoc not found. Install with: winget install JohnMacFarlane.Pandoc"
which tectonic >/dev/null 2>&1 && echo "  OK: tectonic $(tectonic --version 2>&1 | head -1 | awk '{print $2}')" || echo "  INFO: tectonic not found. Install from: https://tectonic-typesetting.github.io"

echo ""
echo "========== Installation Complete =========="
echo ""
echo "Expert Registration (required for sidebar access):"
echo "  Find your session ID in WorkBuddy and run:"
echo "  bash ${SCRIPT_DIR}/scripts/register.sh <SESSION_ID>"
echo ""
echo "Or register manually:"
echo "  python3 scripts/register_expert.py ${EXPERT_DST} --session-id YOUR_SESSION_ID"
