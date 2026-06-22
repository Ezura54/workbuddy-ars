# workbuddy-ars v3.0

> **Academic Research Suite** — From Prompt Engineering to Harness Engineering

workbuddy-ars 是一套学术研究 Agent 框架，将 v2.0 的 Prompt Engineering 架构升级为 v3.0 的 Harness Engineering 架构。

## 核心理念

**AI 是马，Harness 是挽具。** 我们不再信任 AI 的输出，每一步都需要确定性代码来验证。

```
用户输入 → Router (意图分类) → Runtime (编排引擎) → Agent (执行)
                                  │
                                  ├── Hook Chain (质检)
                                  ├── Gate Judge (判定)
                                  └── Passport (审计)
```

## 架构 (4 层)

| 层 | 组件 | 职责 | 关键文件 |
|----|------|------|----------|
| L1 路由 | Router | 意图分类 → workflow + mode | `router/classifier.py`, `router/route_rules.yaml` |
| L2 编排 | Runtime | Phase Loop: spawn → collect → hook → gate → next | `core/runtime.py` |
| L3 验证 | Hooks | 6 个标准质检 Hook | `hooks/*.py`, `hooks/hook_manifest.yaml` |
| L4 审计 | Passport | 每步状态追踪 + hash 链 | `core/passport.py` |

## 快速开始

### 安装

```bash
pip install pyyaml
cd workbuddy-ars-v3
```

### 路由

```bash
python cli.py route "帮我写一篇关于AI在药学中应用的论文"
python cli.py route "审稿这篇论文的方法论部分"
python cli.py route "运行我的统计分析脚本" --save my_plan.json
```

### 全流程执行

```bash
# 演示模式（不使用真实 Agent）
python cli.py run "审稿论文" --passport-dir ./passports

# 交互模式
python cli.py run "写一篇论文" --passport-dir ./passports --interactive
```

### Hook 管理

```bash
# 列出所有注册的 hooks
python cli.py hooks list

# 手动跑 hook
python cli.py hooks run --phase composition --text "p < 0.05 means it's proven..."
```

### Passport 管理

```bash
# 查看护照摘要
python cli.py passport summary passports/deep-research_full_2026-06-22.yaml

# 验证 hash 链
python cli.py passport verify passports/deep-research_full_2026-06-22.yaml
```

### 查看 Agent 计划

```bash
# 查看某个 workflow+mode 的完整 Agent 序列
python cli.py plan show --workflow deep-research --mode full

# 列出所有可用团队
python cli.py plan list
```

## 目录结构

```
workbuddy-ars-v3/
├── core/                    # 框架核心
│   ├── protocol.py          # 数据 Schema（dataclass）
│   ├── runtime.py           # 编排引擎（★ v3.0 新增）
│   ├── passport.py          # Material Passport 管理
│   └── hook_registry.py     # Hook 注册与调度
├── router/                  # 路由层
│   ├── classifier.py        # 意图分类器
│   └── route_rules.yaml     # 路由规则（配置分离）
├── hooks/                   # 质检 Hook（替代 v2.0 的 50+ check 脚本）
│   ├── base.py              # BaseHook 接口
│   ├── integrity_gate.py    # H1: 7-mode AI 失败检测
│   ├── citation_verify.py   # H2: 引用验证
│   ├── temporal_audit.py    # H3: 时间一致性
│   ├── claim_check.py       # H4: 断言检测
│   ├── repro_lock.py        # H5: 可复现性锁定
│   ├── token_budget.py      # H6: Token 预算监控
│   └── hook_manifest.yaml   # Hook 注册清单
├── agents/                  # Agent 定义
│   ├── teams.yaml           # 团队配置
│   └── prompts/             # Agent 角色 prompt
├── templates/               # 输出模板（Jinja2/Markdown）
├── skills/                  # WorkBuddy Skills
│   ├── academic-deep-research/
│   ├── academic-paper-writer/
│   ├── academic-paper-reviewer/
│   ├── academic-pipeline/
│   └── experiment-agent/
├── config.yaml              # 全局配置
├── cli.py                   # 统一 CLI
└── README.md
```

## v2.0 → v3.0 变化

| 维度 | v2.0 | v3.0 |
|------|------|------|
| 编排 | 人工/LLM 搭桥 | Runtime 编排引擎 |
| Hook | 50+ 独立脚本 | 6 个标准 Hook + 统一接口 |
| 数据 | 裸字典分散 3 处 | dataclass 强类型 protocol |
| 路由规则 | 硬编码在 Python | YAML 配置分离 |
| 审计 | 被动写 JSON | hash 链 + verify |
| Token | 手动估算 | Runtime 自动追踪 + 超额告警 |

## API 参考

```python
from router.classifier import Router
from core.runtime import Runtime
from core.hook_registry import HookRegistry
from core.passport import PassportManager

# 路由
router = Router()
plan = router.route("帮我校对论文")

# 运行时
hooks = HookRegistry()
runtime = Runtime("passport.yaml", hooks)

for event in runtime.execute(plan):
    if event.type == "spawn_agents":
        # spawn agents via CodeBuddy Agent tool
        agent_outputs = ...
        events.send(agent_outputs)
    elif event.type == "complete":
        print(event.payload)
```

## License

MIT
