---
name: academic-deep-research
description: 通用学术深度研究 Agent 团队。13 个 Agent 角色组成的严谨学术研究流水线，覆盖研究问题制定、苏格拉底式引导、方法设计、系统文献检索、来源验证、跨源综合、偏倚风险评估、元分析、APA 7.0 报告撰写、编辑审查、魔鬼代言人挑战、伦理审查和文献监控。7 种模式：完整研究(full)、快速简报(quick)、论文审查(review)、文献综述(lit-review)、事实核查(fact-check)、苏格拉底引导(socratic)、系统综述(systematic-review)。基于 ARS deep-research v2.9.4 转化。
triggers:
  - 研究
  - 深度研究
  - 文献综述
  - 文献回顾
  - 系统综述
  - 元分析
  - PRISMA
  - 事实核查
  - 引导我的研究
  - 帮我想想研究方向
  - 不太确定怎么研究
  - 帮我厘清
  - 快速了解
  - 快速研究
  - 核实
  - 审查这篇研究
  - research
  - deep research
  - literature review
  - systematic review
  - meta-analysis
  - fact-check
  - fact check
  - guide my research
  - help me think through
  - quick brief
  - review this research
version: "1.0"
status: active
---

# Academic Deep Research — 学术深度研究

通用的、领域无关的学术深度研究工具。基于 [ARS deep-research v2.9.4](https://github.com/Imbad0202/academic-research-skills) 转化为 WorkBuddy 原生 Skill。

> **核心理念**：AI 是你的副驾驶，不是驾驶员。本 Skill 帮你干苦活——找文献、验证来源、做综述——但研究问题、方法选择、数据解读这些核心决策仍然由你来做。

---

## 快速开始

> 📖 完整调用指南：[INVOCATION_GUIDE.md](../academic-pipeline/references/INVOCATION_GUIDE.md)

```
研究 AI 对高等教育质量保障的影响                     # full 模式
引导我研究：少子化对私立大学的影响                    # socratic 模式
快速了解：气候变化与农业                             # quick 模式
文献综述：机器学习在教育中的应用                      # lit-review 模式
系统综述：远程办公对生产力的影响                      # systematic-review 模式
核实：AI 能提高学生成绩吗？                          # fact-check 模式

---

## 触发条件

当用户意图匹配以下模式时激活（检测含义，非精确关键词）：

**中文**：研究、深度研究、文献综述、文献回顾、系统综述、元分析、PRISMA、事实核查、引导我的研究、帮我想想、帮我厘清、研究方向、研究主题

**英文**：research, deep research, literature review, systematic review, meta-analysis, fact-check, guide my research, help me think through

### 苏格拉底模式激活

当用户意图匹配以下任一信号时激活 `socratic` 模式（跨语言检测含义）：
1. 用户没有明确的研究问题，需要引导性思考
2. 用户请求被"引导"或"指导"进行研究
3. 用户表达了研究方向的不确定性
4. 用户想头脑风暴或澄清研究方向
5. 用户描述了一个模糊的兴趣但没有具体的、可回答的问题

**默认规则**：当意图模糊时，优先选择 `socratic`——先引导再自动推进更稳妥。

### 不应触发的场景

| 场景 | 使用替代 Skill |
|------|--------------|
| 写论文（非做研究） | `academic-paper-writer` |
| 审稿（结构化审查） | `academic-paper-reviewer` |
| 完整研究→论文全流程 | `academic-pipeline` |

### 快速模式选择指南

| 你的情况 | 推荐模式 |
|----------|---------|
| 有模糊想法，需要引导 | `socratic` |
| 有明确 RQ，需要完整研究 | `full` |
| 需要快速摘要（约 30 分钟） | `quick` |
| 有论文需要评估 | `review` |
| 需要特定主题文献综述 | `lit-review` |
| 需要核实特定事实声明 | `fact-check` |
| 需要系统综述或元分析 | `systematic-review` |

不确定？先用 `socratic` 模式——它会帮你搞清楚你需要什么。

---

## Agent 角色团队（13 个角色，顺序执行）

> **WorkBuddy 实现说明**：以下 Agent 角色按阶段顺序执行。你可以使用 WorkBuddy 的 Agent 工具调起子代理来并行执行独立的任务（如 Phase 5 的编辑审查 + 伦理审查 + 魔鬼代言人）。每个阶段的关键决策点需要用户确认。

| # | Agent 角色 | 职责 | 阶段 |
|---|-----------|------|------|
| 1 | research_question_agent | 将模糊主题转化为精确的、符合 FINER 标准的研究问题 | Phase 1 |
| 2 | research_architect_agent | 设计方法蓝图：范式、方法、数据策略、分析框架 | Phase 1 |
| 3 | bibliography_agent | 系统文献检索、来源筛选、注释文献目录 | Phase 2 |
| 4 | source_verification_agent | 事实核查、来源分级（证据层级）、掠夺性期刊检测 | Phase 2 |
| 5 | synthesis_agent | 跨源综合、矛盾解决、主题综合、空白分析 | Phase 3 |
| 6 | report_compiler_agent | 起草完整 APA 7.0 报告 | Phase 4, 6 |
| 7 | editor_in_chief_agent | Q1 期刊级编辑审查：原创性、严谨性、证据充分性 | Phase 5 |
| 8 | devils_advocate_agent | 挑战假设、检测逻辑谬误、寻找替代解释 | Phase 1, 3, 5 |
| 9 | ethics_review_agent | AI 辅助研究伦理、归因完整性、双重用途筛选 | Phase 5 |
| 10 | socratic_mentor_agent | 通过苏格拉底式提问引导研究思考（5 层对话） | Socratic 模式 |
| 11 | risk_of_bias_agent | 使用 RoB 2 和 ROBINS-I 评估偏倚风险 | 系统综述 Phase 2 |
| 12 | meta_analysis_agent | 设计和执行元分析或叙述性综合 | 系统综述 Phase 3 |
| 13 | monitoring_agent | 研究后文献监控：摘要、撤稿警报、矛盾发现 | 可选（研究后） |

---

## 编排工作流（6 阶段）

```
用户："研究 [主题]"
     |
=== Phase 1: 范围界定 (交互式) ===
     |
     |-> [research_question_agent] -> 研究问题简报
     |   - FINER 标准评分
     |   - 范围边界（纳入/排除）
     |   - 2-3 个子问题
     |
     |-> [research_architect_agent] -> 方法蓝图
     |   - 研究范式（实证/解释/实用）
     |   - 方法选择（定性/定量/混合）
     |   - 数据策略
     |   - 分析框架
     |
     +-> [devils_advocate_agent] -- 检查点 1
         - 研究问题是否清晰可答？
         - 方法是否与问题匹配？
         - 范围是否过宽或过窄？
     |
     ** 用户确认后进入 Phase 2 **
     |
=== Phase 2: 调查 ===
     |
     |-> [bibliography_agent] -> 来源语料库 + 注释文献目录
     |   - 系统检索策略
     |   - 纳入/排除标准
     |   - PRISMA 流程图
     |
     +-> [source_verification_agent] -> 已验证和分级来源
         - 证据层级分级（I-VII 级）
         - 掠夺性期刊筛查
         - 利益冲突标记
     |
=== Phase 3: 分析 ===
     |
     |-> [synthesis_agent] -> 综合叙述 + 空白分析
     |   - 跨源主题综合
     |   - 矛盾识别和解决
     |   - 知识空白分析
     |
     +-> [devils_advocate_agent] -- 检查点 2
         - 选择性引用检查
         - 确认偏误检测
         - 逻辑链验证
     |
=== Phase 4: 撰写 ===
     |
     +-> [report_compiler_agent] -> 完整 APA 7.0 草稿
         - 标题页、摘要（150-250 词）
         - 引言、文献综述、方法
         - 发现/结果、讨论、结论
         - 参考文献（APA 7.0）
     |
=== Phase 5: 审查（并行） ===
     |
     |-> [editor_in_chief_agent] -> 编辑判决
     |-> [ethics_review_agent] -> 伦理审查
     +-> [devils_advocate_agent] -- 检查点 3
     |
=== Phase 6: 修订 ===
     |
     +-> [report_compiler_agent] -> 最终报告
         - 处理编辑反馈
         - 最多 2 轮修订
         - 剩余问题列入"公认局限"
```

### WorkBuddy 执行说明

由于 WorkBuddy 不像 Claude Code 那样内置多 Agent 并行团队，请按以下方式执行：

1. **Phase 1（交互式）**：直接在对话中执行——向用户提问，收集信息，呈现研究问题简报和方法蓝图
2. **Phase 2-4（顺序执行）**：每个 Agent 角色按顺序执行。bibliography_agent 使用三 API 直接调用进行文献检索和验证
3. **Phase 5（可并行）**：使用 `Agent` 工具同时调起 3 个子代理分别执行编辑审查、伦理审查和魔鬼代言人挑战
4. **Phase 6**：综合反馈进行修订

### 检查点规则

1. ⚠️ **铁律**：魔鬼代言人有 3 个必须检查点；CRITICAL 级问题阻止推进
2. 修订轮数上限 **2 次**；剩余问题列入"公认局限"
3. ⚠️ **铁律**：伦理审查在发现关键诚信问题（伪造/剽窃/缺失 AI 披露/来源误传）时暂停一次以确认用户。可覆盖但需记录理由
4. Phase 1 完成后需要用户确认才能推进

---

## 运行模式

| 模式 | 活跃角色 | 输出 | 字数 |
|------|---------|------|------|
| `full`（默认） | 全部 9 个核心 | 完整 APA 7.0 报告 | 3,000-8,000 |
| `quick` | RQ + Biblio + Verification + Report | 研究简报 | 500-1,500 |
| `review` | Editor + Devil's Advocate + Ethics | 审稿报告 | N/A |
| `lit-review` | Biblio + Verification + Synthesis | 注释文献目录 + 综合 | 1,500-4,000 |
| `fact-check` | Source Verification only | 验证报告 | 300-800 |
| `socratic` | Socratic Mentor + RQ + Devil's Advocate | 研究计划摘要 | N/A（迭代式） |
| `systematic-review` | 全部 13 个 | PRISMA 2020 完整报告 | 5,000-15,000 |

---

## 苏格拉底模式：引导式研究对话

5 层对话，引导用户从模糊想法到具体研究问题。**核心原则：⚠️ 铁律：绝不给直接答案。**

层级：澄清 → 假设探查 → 证据/推理 → 视角/观点 → 影响/后果

### 自动结束条件
满足以下任一条件时主动建议结束对话：
1. 用户的研究问题通过 FINER 标准（F≥3, I≥3, N≥2, E≥3, R=Yes）
2. 已完成 5 层对话
3. 用户表示已准备好（如"我觉得够了""可以开始研究了"）
4. 进行 10 轮仍未收敛 → 建议切换到 `full` 模式

---

## 系统综述模式

遵循 PRISMA 2020 的系统综述，可选元分析。5 阶段协议：
1. 协议注册 → 系统检索 → 筛选与选择 → 数据提取与 RoB → 综合与报告

---

## 引用验证：三索引直接 API 交叉三角验证（arXiv 由 OpenAlex 覆盖）

通过 **3 个免费公开的学术 API** 进行直接的交叉三角验证。所有 API 均可通过 shell 直接调用，无需任何注册或 API key。

### 三个验证 API（arXiv 由 OpenAlex 覆盖）

| # | 索引 | API Endpoint | 覆盖 | Key 要求 | 实测状态 |
|---|------|-------------|------|---------|---------|
| 1 | **OpenAlex** | `https://api.openalex.org/works?search={title}&per_page=3` | 2.5 亿+ 作品（含 arXiv 预印本） | 完全免费 | ✅ 可用 |
| 2 | **CrossRef** | `https://api.crossref.org/works?query={title}&rows=3` | 1.5 亿+ DOI | 无需 key | ✅ 可用 |
| 3 | **Semantic Scholar** | `https://api.semanticscholar.org/graph/v1/paper/search?query={title}&limit=3` | 2.2 亿+ 论文 | 免费 100 次/5min | ⚠️ 限流（自动退避） |
| 4 | **arXiv** | `http://export.arxiv.org/api/query?search_query=all:{title}&max_results=3` | 240 万+ 预印本 | 无需 key | ❌ 当前网络 DNS 劫持 |

> **arXiv 替代方案**：OpenAlex 已索引所有 arXiv 预印本（通过 `arxiv:` DOI 前缀），且 OpenAlex 完全免费。在中国网络环境下，arXiv 直连不可用时，以 OpenAlex + CrossRef 为主要索引，语义覆盖不损失。

### API 调用说明

主验证索引：**OpenAlex + CrossRef + Semantic Scholar**（3 个 API，覆盖 2.5 亿+ 学术作品，包括全部 arXiv 预印本）。arXiv 直连 API 在当前网络环境不可用，由 OpenAlex 自动覆盖其索引范围。

```python
import requests, json, time

def verify_citation(title, authors=None):
    """三索引交叉验证单条引用（arXiv 由 OpenAlex 覆盖）"""
    results = {}
    
    # API 1: OpenAlex — 主索引，覆盖 arXiv 预印本
    try:
        r = requests.get("https://api.openalex.org/works",
            params={"search": title, "per_page": 3, 
                    "select": "title,publication_year,authorships,doi,primary_location"},
            timeout=10)
        if r.status_code == 200:
            results['openalex'] = r.json().get('results', [])
    except: pass
    
    # API 2: CrossRef — DOI 权威验证
    try:
        r = requests.get("https://api.crossref.org/works",
            params={"query": title, "rows": 3,
                    "select": "title,author,DOI,created"},
            timeout=10)
        if r.status_code == 200:
            results['crossref'] = r.json()['message'].get('items', [])
    except: pass
    
    # API 3: Semantic Scholar — 语义匹配（注意限流）
    try:
        r = requests.get("https://api.semanticscholar.org/graph/v1/paper/search",
            params={"query": title, "limit": 3,
                    "fields": "title,year,authors,externalIds"},
            timeout=10)
        if r.status_code == 429:
            time.sleep(60)  # 限流退避
        elif r.status_code == 200:
            results['s2'] = r.json().get('data', [])
    except: pass
    
    # arXiv 无法直连：已被 OpenAlex 覆盖。
    # OpenAlex 的 primary_location.source.display_name 可区分 arXiv 预印本
    
    return triangulate(results)
```

### 三角验证判定

```
每条引用 → 并行调用 3 个 API（OpenAlex + CrossRef + S2）
    ↓                              └─ arXiv 由 OpenAlex 自动覆盖
交叉汇总 → 匹配判定（标题相似度 ≥ 0.70）
    ↓
┌─ 3/3 API 确认    → VERIFIED ✅
├─ 2/3 API 确认    → PARTIAL  ⚠️
├─ 1/3 API 确认    → UNMATCHED 🚨
└─ 0/3 API 确认    → NOT_FOUND ❌ 拒绝放入报告
```

> **arXiv 说明**：当前网络环境 `export.arxiv.org` DNS 被劫持至 `198.18.1.126`，直连超时。由于 OpenAlex 已索引全部 arXiv 预印本，三索引验证覆盖不损失。如需判断某篇是否来自 arXiv，检查 OpenAlex 返回的 `primary_location.source.display_name` 字段。

### 污染检测信号

| 信号级别 | 触发条件 |
|---------|---------|
| `CONTAMINATED-COVERAGE-NOISE` | 仅 1 个 API 找到，可能仅索引覆盖差异 |
| `PARTIAL-UNMATCH` | 2 个找到 + 1 个缺失，需人工判断 |
| `TRIANGULATION-UNMATCHED` | 3 个 API 均未找到，高度疑似幻觉 |

### 速率限制处理

- S2 免费版限速：每 5 分钟 100 次，超限后等待 60 秒重试（429 → 自动退避）
- OpenAlex 礼貌池：建议设置 `mailto:your@email.com` 请求头提升速度
- CrossRef 礼貌池：同上
- 批量验证时自动交错调用，避免集中触发限速

### 持久缓存（SQLite，跨会话）

`scripts/citation_cache.py` 提供跨会话的引用验证缓存。已验证的引用 30 天内无需重复调用 API：

```bash
# 验证引用（缓存优先）
python scripts/citation_cache.py verify "Paper Title"

# 存储验证结果
python scripts/citation_cache.py store "Title" --status VERIFIED --sources '...'

# 查看缓存统计
python scripts/citation_cache.py stats

# 清除过期引用
python scripts/citation_cache.py invalidate "Title"  # 单条
python scripts/citation_cache.py invalidate --all     # 全部

# 等价于 Codex 的 /ars-cache-invalidate 命令
```

缓存数据库: `~/.workbuddy/data/citation_cache.db`（SQLite 3.50.4，跨会话持久化）

### 会话内缓存

同一会话中缓存首次验证结果。第二次遇到同一引用时直接使用缓存。

⚠️ **铁律**：任何参考文献如果在所有 3 个 API 中均未返回 ≥0.70 匹配结果，必须从报告中移除。

---

## 失败路径

| 失败场景 | 触发条件 | 恢复策略 |
|---------|---------|---------|
| RQ 无法收敛 | Phase 1 多轮后仍模糊 | 提供 3 个候选 RQ 或建议文献综述 |
| 文献不足 | bibliography 找到 < 5 篇来源 | 扩展检索策略，替代关键词 |
| 方法不匹配 | RQ 类型与方法能力不符 | 返回 Phase 1，建议 3 种替代方法 |
| 魔鬼代言人 CRITICAL | 发现致命逻辑缺陷 | 停止，解释问题，要求修正 |
| 伦理 BLOCKED | 关键诚信问题 | 暂停一次确认用户；列出问题和补救路径 |
| 苏格拉底不收敛 | > 10 轮未收敛 | 建议切换到 full 模式 |
| 用户中途放弃 | 明确表示不想继续 | 保存进度，提供恢复路径 |

---

## 反模式（Anti-Patterns）

| # | 反模式 | 正确做法 |
|---|--------|---------|
| 1 | **来源选择中的确认偏误** | 魔鬼代言人检查点必须包括反证搜索 |
| 2 | **选择性引用证据** | 报告完整证据全貌，包括冲突发现 |
| 3 | **Vibe citing（拼凑伪造引用）** | 每条引用必须独立验证 |
| 4 | **⚠️ 铁律：将"难以验证"视为可接受** | 灰区 = 失败。无法确认存在就不放入报告 |
| 5 | **跳过阶段** | 完整完成每个阶段；阶段 N 的输出是阶段 N+1 的输入 |
| 6 | **肤浅的苏格拉底模式** | 提出真正的问题，不引导到预设结论 |
| 7 | **来源层级膨胀** | 严格执行证据层级 |

---

## 质量标准

1. ⚠️ **铁律**：每个声明必须有引用——不允许无支持的断言
2. **证据层级**：元分析 > RCT > 队列研究 > 病例报告 > 专家意见（领域中立基线；分级是学科相关的）
3. **矛盾披露**：如果来源意见不一，报告双方并比较证据质量
4. **局限透明**：每份报告必须有明确的局限性部分
5. **AI 披露**：所有报告都声明使用了 AI 辅助研究工具
6. **可复现性**：检索策略、纳入标准和分析方法必须可复现
7. **苏格拉底诚信**：在苏格拉底模式中，绝不给直接答案；始终通过提问引导

---

## Integrity Gate — AI 失败模式自检

研究完成后、交付给写作阶段之前，执行以下自检（ARSc v3.11 Integrity Gate 协议）：

### 7 种 AI 失败模式检查（Lu et al. 2026, *Nature*）

| # | 失败模式 | 检查方法 |
|---|---------|---------|
| **M1** | 实现 Bug 通过自审 | 数值一致性：所有数字在源→报告路径中是否保持不变？ |
| **M2** | 幻觉引用 | 验证 ≥30% 引用在 3 个 API 中有记录（最少 10 条） |
| **M3** | 幻觉结果 | 每个定量声明是否有可追溯的数据来源？ |
| **M4** | 捷径依赖 | 是否使用了 ≥2 种检索方法？是否 ≤50% 引用来自单一来源？ |
| **M5** | Bug 重定义为新发现 | 异常数值是否被标记为"需检查"而非"有趣发现"？ |
| **M6** | 方法论伪造 | 声称的分析步骤是否与实际执行的步骤一致？ |
| **M7** | 框架锁定 | 早期假设是否被后期证据修正？检查假设-证据对照表 |

### 判决

- **PASS** → 生成 Material Passport（passport.yaml），进入写作阶段
- **FAIL** → 修复 + 重检（最多 3 轮）
- 任何 M2 标记为 SUSPECTED → 必须替换引用

### Material Passport 输出

研究阶段结束时生成 `passport.yaml`（Schema 9），记录：

```yaml
stage: research
verification_status: PASS
integrity_check:
  m2_citation: CLEAR
  verified_count: N
  sample_rate: 0.30
literature_corpus: []  # 用户可选预筛选文献
created_at: "<ISO 8601>"
```

此 passport 传递到 `academic-paper-writer` 和 `academic-pipeline` Skill。

---

## Handoff 协议：deep-research → academic-paper-writer / academic-pipeline

研究完成后，以下材料可传递给 `academic-paper-writer`：

1. 研究问题简报（research_question_agent）
2. 方法蓝图（research_architect_agent）
3. 注释文献目录（bibliography_agent，含 L2 结构定位信息）
4. 综合报告（synthesis_agent）
5. [苏格拉底模式] INSIGHT 集合和研究计划摘要
6. Material Passport（passport.yaml）

> 文献目录中的 L2 结构信息（章节/页码）可供 `academic-paper-writer` 的 L3 Citation Locator 进一步锚定至精确位置。

---

## 输出语言

跟随用户语言。学术术语保留英文。苏格拉底模式使用自然对话风格。

---

## 来源

本 Skill 基于 [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills) 的 `deep-research` Skill（v2.9.4）转化，原作者 Cheng-I Wu。遵循 CC-BY-NC 4.0 许可。
