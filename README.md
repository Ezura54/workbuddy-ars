# WorkBuddy Academic Research Suite (ARS)

基于 [Academic Research Skills v3.11.1](https://github.com/Imbad0202/academic-research-skills) 转化为 WorkBuddy 原生 Skill + Expert 的完整学术研究 AI 协作系统。

## 能力覆盖

| 模块 | 类型 | 功能 |
|------|------|------|
| `skills/academic-deep-research` | Skill | 13 Agent, 7 模式深度研究 |
| `skills/academic-paper-writer` | Skill | 12 Agent, 10 模式论文写作 |
| `skills/academic-paper-reviewer` | Skill | 7 Agent, 6 模式论文审稿 |
| `skills/academic-pipeline` | Skill | 10 阶段全流程编排 |
| `skills/experiment-agent` | Skill | 4 模式实验执行 |
| `expert/` | Expert（专家团） | 统一入口 + 5 人团队协作 |

## 快速安装

```bash
# 1. 克隆仓库
git clone https://github.com/ezura54/workbuddy-ars.git
cd workbuddy-ars

# 2. 安装 Skills
cp -r skills/academic-deep-research ~/.workbuddy/skills/
cp -r skills/academic-paper-writer ~/.workbuddy/skills/
cp -r skills/academic-paper-reviewer ~/.workbuddy/skills/
cp -r skills/academic-pipeline ~/.workbuddy/skills/
cp -r skills/experiment-agent ~/.workbuddy/skills/

# 3. 安装 Expert（专家团 — 可选）
mkdir -p ~/.workbuddy/plugins/marketplaces/my-experts/plugins/academic-research-suite
cp -r expert/* ~/.workbuddy/plugins/marketplaces/my-experts/plugins/academic-research-suite/

# 4. 注册 Expert 到 WorkBuddy
python3 scripts/register_expert.py ~/.workbuddy/plugins/marketplaces/my-experts/plugins/academic-research-suite --session-id YOUR_SESSION_ID

# 5. 安装 Python 依赖
pip install requests pyyaml
```

## 使用方式

### Expert（侧边栏）
WorkBuddy 左侧栏 → 专家 → "学术研究套件" → 输入需求

### 自然语言
```
研究 AI 对高等教育质量保障的影响
写论文：少子化对私立大学的影响
审查这篇论文：[粘贴论文]
完整研究流程：气候变化对农业的影响
```

### Codex 风格
```
$academic-research-suite ars-reviewer 审查这篇论文
ars-plan 我的论文
ars-full 少子化对大学的影响
```

## 工具链（已预装）

| 工具 | 版本 | 用途 |
|------|------|------|
| python-docx | 已就绪 | Python 直生 DOCX |
| Pandoc | 3.6.4 | MD → DOCX 转换 |
| Tectonic | 0.15.0 | LaTeX → PDF 编译 |
| Python | 3.13.12 (numpy, scipy) | 实验执行 |
| R | 4.5.3 | 统计计算 |

## 目录结构

```
workbuddy-ars/
├── skills/
│   ├── academic-deep-research/SKILL.md    (13 Agent, 7 模式)
│   ├── academic-paper-writer/SKILL.md     (12 Agent, 10 模式)
│   ├── academic-paper-reviewer/SKILL.md   (7 Agent, 6 模式)
│   ├── academic-pipeline/
│   │   ├── SKILL.md                       (10 阶段编排器)
│   │   ├── scripts/                       (55 Python 脚本)
│   │   ├── templates/                     (22 模板)
│   │   └── references/                    (调用指南)
│   └── experiment-agent/SKILL.md          (4 模式)
├── expert/
│   ├── .codebuddy-plugin/plugin.json      (专家配置)
│   └── agents/                            (5 位团队成员)
├── scripts/                               (安装工具)
└── README.md
```

## 三版本对比

| | Claude Code v3.11.1 | Codex v0.1.11 | WorkBuddy v1.0 |
|---|---|---|---|
| SKILL.md | 4 | 5 WORKFLOW | 5 |
| Python 脚本 | 20+ | 20+ | 55 |
| 模板 | 20 | 20 | 22 |
| 覆盖率 | 90% | 95% | 94% |

## 来源

基于 [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills) 转化，原作者 Cheng-I Wu。遵循 CC-BY-NC 4.0 许可。
