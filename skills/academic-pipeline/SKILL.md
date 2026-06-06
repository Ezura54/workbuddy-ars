---
name: academic-pipeline
description: 学术研究全流程编排器。串联 deep-research → paper-writer → paper-reviewer 三大 Skill，10 阶段流水线：研究→写作→诚信验证(2.5)→审稿→苏格拉底辅导→修订→再审(3')→残余辅导→再修订→终验(4.5)→格式化→过程总结。含 Material Passport（物证护照）、Integrity Gate（AI 失败模式检查）、Checkpoint 系统、Collaboration Depth（6 维协作质量评分）。基于 ARS academic-pipeline v3.11.1 转化。
triggers:
  - 完整研究流程
  - 学术流水线
  - 全流程
  - 从研究到论文
  - end-to-end research
  - 开始研究并写论文
  - 学术 pipeline
  - 论文全流程
  - 一键研究写作
  - "$academic-research-suite"
  - ars-plan
  - ars-outline
  - ars-full
  - ars-reviewer
  - ars-lit-review
  - ars-citation-check
  - ars-format-convert
  - ars-revision
  - ars-revision-coach
  - ars-abstract
  - ars-disclosure
  - ars-mark-read
  - Use academic-research-suite
version: "1.0"
status: active
---

# Academic Pipeline — 学术研究全流程编排器

串联三个子 Skill 的 10 阶段编排系统。基于 ARS academic-pipeline v3.11.1 转化，核心架构完整保留。

---

### 快速开始

> 📖 完整调用指南：[INVOCATION_GUIDE.md](references/INVOCATION_GUIDE.md)

```
完整研究流程：AI 对高等教育质量保障的影响
从研究到论文：少子化和大学质量管理
端到端研究：气候变化对农业生产率的影响

# Codex 风格调用（统一入口）：
Use $academic-research-suite to plan a paper on AI in education
$academic-research-suite: ars-reviewer 审查这篇论文
ars-plan 我的论文
ars-full 少子化对大学的影响

# 优先使用路由规划器预先查看执行计划：
python scripts/planner.py "完整研究流程：AI 对教育的影响"
python scripts/planner.py --spawn-plan "完整研究流程：AI 对教育的影响"

---

## Full-Runtime Planner（路由规划器）

`scripts/planner.py` 是确定性的意图分类和路由引擎。输入自然语言，输出结构化的 JSON 路由计划：

```bash
python scripts/planner.py "用户输入"     # 人类可读输出
python scripts/planner.py --json "输入"  # JSON 格式输出
```

### 路由覆盖（6 条工作流，28 种模式）

| 工作流 | Skill | 模式数 |
|--------|-------|:--:|
| deep-research | `academic-deep-research` | 7 |
| academic-paper | `academic-paper-writer` | 10 |
| academic-paper-reviewer | `academic-paper-reviewer` | 6 |
| academic-pipeline | `academic-pipeline` | 1 |
| experiment-agent | `experiment-agent` | 4 |

### 路由示例

```
"我想写论文但不太确定方向"          → deep-research:socratic
"完整研究流程：AI对教育的影响"      → academic-pipeline:full
"帮我检查这篇论文的方法论问题"       → academic-paper-reviewer:methodology-focus
"运行我的实验 python analysis.py"   → experiment-agent:run
"帮我规划论文结构"                  → academic-paper:plan
```

### Codex 风格别名（统一入口）

输入以 `$academic-research-suite` 或 `ars-*` 开头时，自动路由到对应工作流：

| 别名 | 路由 |
|------|------|
| `$academic-research-suite` + 研究意图 | `deep-research` |
| `$academic-research-suite` + 写作意图 | `academic-paper` |
| `$academic-research-suite` + 审稿意图 | `academic-paper-reviewer` |
| `$academic-research-suite` + 全流程意图 | `academic-pipeline` |
| `ars-plan` | `academic-paper:plan` |
| `ars-outline` | `academic-paper:outline-only` |
| `ars-full` | `academic-pipeline:full` |
| `ars-reviewer` | `academic-paper-reviewer:full` |
| `ars-lit-review` | `academic-paper:lit-review` |
| `ars-citation-check` | `academic-paper:citation-check` |
| `ars-format-convert` | `academic-paper:format-convert` |
| `ars-revision` | `academic-paper:revision` |
| `ars-revision-coach` | `academic-paper:revision-coach` |
| `ars-abstract` | `academic-paper:abstract-only` |
| `ars-disclosure` | `academic-paper:disclosure` |

### 确定性保证

同一输入 → 同一输出（无随机性）。基于正则表达式的优先级匹配，不使用 LLM 进行分类。

### 不应触发的场景

| 场景 | 使用替代 Skill |
|------|--------------|
| 只需要做研究（不写论文） | `academic-deep-research` |
| 只需要写论文（有现成研究结果） | `academic-paper-writer` |
| 只需要审稿 | `academic-paper-reviewer` |

---

## Quality Gate Hooks（自动化质量门禁）

`scripts/hooks.py` 是阶段间自动质量检查系统，模拟 ARS 的 PreToolUse/PostToolUse Hook 行为：

```bash
# 创建新的 Material Passport
python scripts/hooks.py init-passport --passport passport.yaml

# Stage 2.5 诚信验证（30% 引用抽样）
python scripts/hooks.py check --stage 2.5 \
    --passport passport.yaml \
    --draft paper_draft.md \
    --citations refs.json

# Stage 4.5 最终诚信验证（100% 全量）
python scripts/hooks.py check --stage 4.5 \
    --passport passport.yaml \
    --draft paper_final.md \
    --citations refs_all.json \
    --sample-rate 1.0

# 独立引用验证
python scripts/hooks.py verify-citations --citations refs.json

# 手动更新护照状态
python scripts/hooks.py update-passport --passport passport.yaml \
    --stage 4.5 --status VERIFIED
```

### Hook 工作流

```
Stage N 完成 → 运行 hooks.py check → 
    ↓
  ┌─ PASS  → 更新 passport.yaml + 推进到 Stage N+1
  └─ FAIL  → 显示失败模式 + 要求修正 + 重验（最多 3 轮）

---

## Cross-Model Review（跨模型审稿）

`scripts/cross_model_review.py` 通过 4 种独立的审稿人人格配置模拟多模型审稿。每种人格有不同的怀疑度、宽容度和关注领域。

### 四种审稿人格

| 人格 | 模拟模型 | 怀疑度 | 焦点 |
|------|---------|:--:|------|
| Strict Methodologist | Claude Opus | 90% | 统计、实验设计、可复现性 |
| Domain Expert | GPT-4 | 50% | 文献覆盖、理论贡献 |
| Devil's Advocate | Claude Sonnet | 100% | 核心论点、逻辑谬误 |
| Cross-Disciplinary | Gemini Pro | 60% | 跨学科、实践影响 |

### 使用方式

```bash
python scripts/cross_model_review.py paper.md --profiles all --agent-plan
python scripts/cross_model_review.py paper.md --external --api claude  # 需 API key
```

### 交叉验证

- 分数差 > 15 分 → 触发重审
- 全部一致 → 谄媚警告
- DA CRITICAL → 不可 Accept

---

## 流水线总览

```
阶段1  研究       → [academic-deep-research]        → RQ 简报 + 文献目录
    ↓
 [可选桥接]       → [experiment-agent]              → 实验设计 + 执行 + 验证
    ↓
阶段2  写作       → [academic-paper-writer]         → 论文草稿
阶段2.5 诚信验证  → [Integrity Gate]               → 物证护照 + 失败模式检查
阶段3  审稿       → [academic-paper-reviewer]       → 5 人评审包 + 修订路线图
阶段3→4 辅导     → [EIC 苏格拉底对话]              → 修订策略
阶段4  修订       → [academic-paper-writer rev]     → 修订稿
阶段3' 再审       → [academic-paper-reviewer re]    → 验证审查 + 新决定
阶段3'→4' 辅导   → [EIC 残余对话]                  → 残余问题处理
阶段4' 再修订     → [academic-paper-writer rev]     → 终稿（内容冻结）
阶段4.5 终验      → [Final Integrity Gate]          → 100% 引用验证 ✅
阶段5  格式化     → [formatter]                     → MD + DOCX + PDF
阶段6  过程总结   → [Pipeline Summary]              → 协作质量报告 + 审计日志
```

---

## 驱动方式

本 Skill 是编排器，不独立执行。激活后依次调用三个子 Skill 完成各阶段。阶段间有明确的门禁检查点。

### 检查点系统

| 类型 | 符号 | 说明 |
|------|------|------|
| **决策检查点** | 🧑 | 用户必须确认才能推进（选择分支或批准） |
| **诚信门禁** | ✓ | 机器验证 → 用户确认（不可跳过） |

---

## 阶段详解

### 阶段 1：研究 🧑

委托给 `academic-deep-research` Skill。

**产出**：RQ 简报、方法蓝图、注释文献目录（S2 验证）、综合报告

**检查点** 🧑：用户确认 RQ + 方法。机器检查：引用在 ≥1 API 中有记录。

---

### 阶段 2：写作 🧑

委托给 `academic-paper-writer` Skill。

**产出**：论文配置记录、大纲、论证图、草稿、双语摘要

**检查点** 🧑：用户批准大纲。机器检查：抗泄露协议（无 `[MATERIAL GAP]`）、图表验证（10 点 APA 清单，最多 2 轮修订）

---

### 阶段 2.5：诚信验证 ✓

**这是第一道不可跳过的门禁。**

#### Integrity Gate — 7 种 AI 失败模式检查清单

基于 Lu et al. (2026, *Nature* 651:914-919) 的自主 AI 研究系统分析，按规范顺序检查：

| # | 失败模式 | 检查内容 |
|---|---------|---------|
| **M1** | 实现 Bug 通过 AI 自审 | 检查统计输出是否在摘要中正确报告（数值一致性） |
| **M2** | **幻觉引用** | 每条引用是否在 ≥1 个 API 中有记录？抽样 ≥30% 或最少 10 条 |
| **M3** | 幻觉实验结果 | 报告中的数值结果是否有生成来源（非凭空出现）？ |
| **M4** | 捷径依赖 | 是否过度依赖单一来源或方法？检查方法多样性 |
| **M5** | 实现 Bug 重构为新颖洞察 | 异常结果是否被包装为"发现"而非错误？ |
| **M6** | 方法论伪造 | 声称的分析方法是否与产出证据一致？ |
| **M7** | 早期阶段框架锁定 | 阶段性假设是否在后期证据面前被修正？检查假设-证据-结论链 |

#### 判决

```
PASS    → 所有 7 模式 CLEAR → 推进到审稿
FAIL    → 任一模式 SUSPECTED → 修复 + 重验证（最多 3 轮）
BLOCKED → 模式 1/3/5/6 证据不足 → 暂停，等待用户提供额外材料
```

#### 产出

**Material Passport（物证护照）** — 记录验证状态的 YAML 文档：

```yaml
# passport.yaml — Schema 9 物证护照
pipeline_version: "1.0"
stage: 2.5
verification_status: PASS  # PASS | FAIL | BLOCKED
created_at: "2026-06-06T18:30:00+08:00"

integrity_gate_25:
  status: PASS
  modes:
    M1_implementation_bug: CLEAR
    M2_hallucinated_citation: CLEAR
    M3_hallucinated_result: CLEAR
    M4_shortcut_reliance: CLEAR
    M5_bug_as_insight: CLEAR
    M6_methodology_fabrication: CLEAR
    M7_frame_lock: CLEAR
  claim_sampling:
    sample_rate: 0.30
    sample_count: 12
    verified: 12
    suspected: 0

repro_lock: null  # 可复现性声明（null = 未声明）

literature_corpus:  # 用户可选的预筛选文献
  adapter: null
  entries: []

reset_boundary: []  # 跨会话恢复标记
```

---

### 阶段 3：审稿 🧑

委托给 `academic-paper-reviewer` Skill。

**产出**：5 份审查报告 + 编辑决定（Accept / Minor / Major / Reject）+ 修订路线图

**检查点** 🧑：用户审查编辑决定。机器检查：魔鬼代言人让步阈值（得分 ≥4/5 才让步）、攻击强度通过修订保持

#### ✨ Sprint Contract 协议（新增）

审稿人在看到论文全文前，先提交评分计划（预承诺）：

```
Phase 1（论文盲审）：
  - 声明可接受的证据类型
  - 设定方法论严格性阈值
  - 定义失败条件及其严重性优先级

Phase 2（论文可见）：
  - 依据预承诺评分
  - 禁止事后修改评分标准
```

---

### 阶段 3→4：苏格拉底修订辅导 🧑

EIC 通过对话引导用户处理审稿意见。

**结构**：最多 8 轮苏格拉底对话。用户可说"直接帮我改"来跳过。

**产出**：用户自订修订策略 + 重排序修订路线图

---

### 阶段 4：修订 🧑

委托给 `academic-paper-writer`（revision 模式）。

**检查点** 🧑：用户确认修改。机器检查：评分轨迹追踪（按维度），退步的维度被标记。

---

### 阶段 3'：再审 🧑

委托给 `academic-paper-reviewer`（re-review 模式）。

**硬上限**：最多 1 轮再修订；总计 2 轮修订循环。

**产出**：R&R 可追溯矩阵（作者声明 + 已验证？列）+ 新决定

---

### 阶段 4'：再修订 🧑

委托给 `academic-paper-writer`（revision 模式，内容冻结起点）。

**检查点** 🧑：用户确认内容冻结。此后不允许再进入审稿循环。

---

### 阶段 4.5：最终诚信验证 ✓

**第二道不可跳过的门禁。零容忍。**

7 种失败模式全部重新检查，100% 引用覆盖验证，最终物证护照。任何在 2.5 阶段标记为 SUSPECTED 的模式必须在 4.5 变为 CLEAR 或被用户明确覆盖。

#### ✨ 声明-引用对齐审计（Claim-Audit，opt-in）

输入 `ARS_CLAIM_AUDIT=1`（默认关闭）启用：

```
每条核心声明 → 通过 L3 锚定定位来源位置 → LLM 判断引用是否支持声明
    ↓
5 类结果：
  ✅ SUPPORTED       — 引用支持声明（L3 锚定验证通过）
  ⚠️ LOW-WARN       — 付费墙/无法获取全文
  🚨 HIGH-WARN      — 引用不支持声明（潜在伪造）
  ⚠️ UNMATCHED-LOCATOR — 无 L3 锚定，无法精确定位
  ❌ ANCHORLESS     — 声明无任何引用出处
```

> Claim-Audit 依赖 `academic-paper-writer` 的 L3 Citation Locator 协议——每条声明必须带有 `<!--anchor:kind:value-->` 标记才能精确定位来源。

#### ✨ 时间完整性规则（Temporal Verification）

5 道时间一致性检查：

| 检查 | 触发条件 |
|------|---------|
| P1 运算一致性 | 统计数值是否自洽？（如 n=50, mean=3.2, SD=1.1, range=2-5 → 检查一致性） |
| P2 时代错位 | 引用是否早于事件发生时间？（如"Smith 2020 讨论了 2023 年的政策"） |
| P3 比较方向 | 比较语句的时间属性是否正确？（"before/after/while" 的时间顺序） |
| P4 因果关系 | 因果声明的时间顺序是否成立？（因必在果之前，非同期事件不能声称因果） |
| P5 指示词一致性 | 时间指示词是否与上下文匹配？（"recently" = 5 年内 "historically" = 20+ 年） |

⚠️ **铁律**：任何时间错误（P1-P5）必须在终稿前修正，不得以"公认局限"绕过。

---

### 阶段 5：格式化 🧑

调用 `academic-paper-writer`（format-convert 模式）。

**输出顺序**：Markdown → python-docx（APA） → Pandoc（引用处理，如 BibTeX） → Tectonic（LaTeX→PDF，可选）

**硬门禁**：如有未解决的高危声明标记，拒绝输出。

---

### 阶段 6：过程总结 🧑

#### ✨ Collaboration Depth — 6 维协作质量评分

| 维度 | 评分（1-100） | 说明 |
|------|:---:|------|
| **委托强度** | _auto_ | AI 承担的执行工作量占比 |
| **认知警觉度** | _auto_ | 用户对 AI 输出的挑战/修正频率 |
| **认知重分配** | _auto_ | 用户被释放用于高阶思考的时间比例 |
| **区域分类** | _auto_ | 工作在哪个认知区域（探索/执行/审查） |
| **诚信一致性** | _auto_ | 7 种失败模式在各阶段的检出-修复率 |
| **全流程完整性** | _auto_ | 门禁通过率 + 修订循环效率 |

最终产出：论文创建过程记录（MD + PDF）+ AI 自反思报告 + 评分轨迹可视化。

---

## 失败模式应急矩阵

| 门禁失败 | 状态 | 最大重试 | 耗尽后行为 |
|---------|------|:--:|----------|
| 2.5 FAIL | 返回阶段 2 | 3 轮 | 用户覆盖 + 记录理由 |
| 3 决定 = Reject | 终止流水线 | — | 输出审稿包，建议重写阶段 1 |
| 3' 决定 = Major | 残余辅导 + 4' | 1 轮 | 强制推进到 4.5 |
| 4.5 FAIL | 返回 4' | 无限制 | 必须解决才能终稿 |
| 修订循环 | 全局计数器 | 2 轮 | 强制推进，剩余问题标记为"公认局限" |

---

## 环境变量（opt-in）

| Flag | 效果 |
|------|------|
| `ARS_CLAIM_AUDIT=1` | 启用阶段 4.5 声明-引用对齐审计（默认关闭） |
| `ARS_SOCRATIC_READING_PROBE=1` | 启用苏格拉底阅读检查探针 |
| `ARS_PASSPORT_RESET=1` | 推进所有 FULL 检查点为物证护照重置边界 |

---

## Handoff 协议

| 阶段 | 传递材料 |
|------|---------|
| 1→2 | passport.yaml + RQ 简报 + 文献目录 + 综合报告 |
| 2→2.5 | 论文草稿 + 参考文献列表 |
| 2.5→3 | passport.yaml（状态 PASS）+ 论文草稿 |
| 3→4 | 修订路线图 + 编辑决定 |
| 4→3' | 修订稿 + 逐点回复 |
| 3'→4.5 | R&R 可追溯矩阵 + 新 passport |
| 4.5→5 | passport.yaml（状态 VERIFIED）+ 终稿 |

---

## 来源

本 Skill 基于 [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills) 的 `academic-pipeline` Skill（v3.11.1）转化，原作者 Cheng-I Wu。遵循 CC-BY-NC 4.0 许可。
