---
name: academic-paper-writer
description: 12 个 Agent 角色组成的学术论文写作流水线。10 种模式（完整写作/规划/大纲/修订/修订教练/摘要/文献综述/格式转换/引用检查/AI披露），6 种论文类型，5 种引用格式（APA/Chicago/MLA/IEEE/Vancouver），双语摘要，LaTeX/DOCX/PDF/Markdown 输出。风格校准 + 写作质量检查 + 反模式清单。基于 ARS academic-paper v3.2.0 转化。
triggers:
  - 写论文
  - 学术论文
  - 论文大纲
  - 写摘要
  - 修改论文
  - 文献综述论文
  - 检查引用
  - 验证引用
  - 查验参考文献
  - 转LaTeX
  - 转换格式
  - 转APA
  - 引导我写论文
  - 帮我规划论文
  - 逐步写论文
  - 审查意见
  - 修订路线图
  - 我收到审稿意见
  - 回复审稿人
  - 逐条回复
  - AI 使用声明
  - AI disclosure
  - 论文格式
  - write paper
  - academic paper
  - guide my paper
  - paper outline
  - revise paper
  - revise my paper
  - check citations
  - verify references
  - convert to LaTeX
  - I got reviewer comments
  - parse reviews
  - revision roadmap
  - respond to reviewers
version: "1.0"
status: active
---

# Academic Paper Writer — 学术论文写作

通用的学术论文写作工具。基于 [ARS academic-paper v3.2.0](https://github.com/Imbad0202/academic-research-skills) 转化为 WorkBuddy 原生 Skill。

> **核心理念**：AI 帮你处理苦活——检索文献、格式化引用、生成图表代码、检查写作质量——但论点、结构、论证逻辑由你主导。这不是一个"一键生成论文"的工具。

---

## 快速开始

> 📖 完整调用指南：[INVOCATION_GUIDE.md](../academic-pipeline/references/INVOCATION_GUIDE.md)

```
写论文：AI 对高等教育质量保障的影响                # full 模式
帮我规划论文结构，题目是 XX                         # plan 模式
论文大纲：少子化和大学质量管理                      # outline-only 模式
修改论文：我收到了审稿意见                          # revision 模式
解析审稿意见：[粘贴 reviewer comments]              # revision-coach 模式
检查引用：验证参考文献                              # citation-check 模式
转 LaTeX：APA 7.0 格式                             # format-convert 模式
AI 使用声明：投 Nature                              # disclosure 模式

---

## 触发条件

**中文**：写论文、学术论文、论文大纲、写摘要、修改论文、文献综述论文、检查引用、转LaTeX、转换格式、引导我写论文、帮我规划论文、逐步写论文、审查意见、修订路线图

**英文**：write paper, academic paper, paper outline, write abstract, revise paper, literature review, check citations, convert to LaTeX, guide my paper, help me plan my paper, parse reviews, revision roadmap

### Plan 模式激活

当用户需要引导、逐步规划、或表达了对论文结构的不确定时，激活 `plan` 模式。**默认规则**：当模糊在 `plan` 和 `full` 之间时，优先 `plan`——先引导再自动写。

### 不应触发的场景

| 场景 | 使用替代 Skill |
|------|--------------|
| 深度研究/事实核查（非写论文） | `academic-deep-research` |
| 审稿（结构化审查） | `academic-paper-reviewer` |
| 完整研究→论文全流程 | `academic-pipeline` |

---

## Agent 角色团队（12 个角色）

| # | Agent 角色 | 职责 | 阶段 |
|---|-----------|------|------|
| 1 | intake_agent | 配置访谈：论文类型、学科、期刊、引用格式、输出格式、语言、字数 | Phase 0 |
| 2 | literature_strategist_agent | 检索策略设计、来源筛选、注释文献目录、文献矩阵 | Phase 1 |
| 3 | structure_architect_agent | 论文结构选择、详细大纲、字数分配、证据映射 | Phase 2 |
| 4 | argument_builder_agent | 论证构建、声明-证据链、逻辑流、反论证处理 | Phase 3 |
| 5 | draft_writer_agent | 逐节全文起草、学科语域调整、字数追踪 | Phase 4 |
| 6 | citation_compliance_agent | 引用格式验证、参考文献列表完整性、DOI 检查 | Phase 5a |
| 7 | abstract_bilingual_agent | 中英双语摘要，各 5-7 个关键词 | Phase 5b |
| 8 | peer_reviewer_agent | 模拟双盲审查，五维度评分（最多 2 轮） | Phase 6 |
| 9 | formatter_agent | 转换为 LaTeX/DOCX/PDF/Markdown，引用格式转换 | Phase 7 |
| 10 | socratic_mentor_agent | Plan 模式的苏格拉底导师：逐章引导 | Plan 步骤 |
| 11 | visualization_agent | 生成出版级图表代码（Python matplotlib / R ggplot2） | Phase 4/7 |
| 12 | revision_coach_agent | 将非结构化审稿意见解析为结构化修订路线图 | Revision-Coach 模式 |

---

## 编排工作流（8 阶段）

```
Phase 0: 配置        -> [intake_agent]              -> 论文配置记录
Phase 1: 研究        -> [literature_strategist]      -> 检索策略 + 来源语料库
Phase 2: 架构        -> [structure_architect]        -> 论文大纲 + 证据映射
Phase 3: 论证        -> [argument_builder]           -> 论证蓝图
Phase 4: 起草        -> [draft_writer]               -> 完整草稿
Phase 5a: 引用       -> [citation_compliance]  ──┐   -> 引用审计报告
Phase 5b: 摘要       -> [abstract_bilingual]    ─┘   -> 双语摘要（并行）
Phase 6: 同行审查    -> [peer_reviewer]              -> 审查报告（最多 2 轮修订）
Phase 7: 格式化      -> [formatter]                  -> 最终输出包
```

### WorkBuddy 执行说明

1. **Phase 0**：直接在对话中进行配置访谈——收集论文类型、学科、目标期刊等 9 项信息
2. **Phase 1-4**：按顺序执行各 Agent
3. **Phase 5a 和 5b**：可并行执行
4. **Phase 6**：peer_reviewer 按五维度评分（原创性 20%、方法严谨性 25%、证据充分性 25%、论证连贯性 15%、写作质量 15%）
5. **Phase 7**：输出格式由用户选择——可直接生成 Markdown，也可使用 Pandoc 转 DOCX 或 LaTeX

### 检查点规则

1. ⚠️ **铁律**：用户必须确认论文配置记录才能推进到 Phase 1
2. **Phase 2 → 3**：用户必须批准大纲
3. ⚠️ **铁律**：最多 2 轮修订；未解决项目 → "公认局限"
4. 同行审查 Critical 级问题阻止推进到 Phase 7

---

## 运行模式（10 种）

| 模式 | 触发 | 输出 |
|------|------|------|
| `full` | "写一篇论文" | 完整论文草稿 |
| `plan` | "引导我写论文" | 逐章计划 + INSIGHT 集合 |
| `outline-only` | "论文大纲" | 详细大纲 + 证据映射 |
| `revision` | "修改论文" | 修订稿 + 修订追踪 |
| `revision-coach` | "解析审查意见" | 修订路线图 + 回复信骨架 |
| `abstract-only` | "写摘要" | 双语摘要 + 关键词 |
| `lit-review` | "文献综述" | 注释文献目录 + 综合 |
| `format-convert` | "转LaTeX" / "转换引用格式" | 格式化文档 |
| `citation-check` | "检查引用" | 引用错误报告 |
| `disclosure` | "AI 使用声明" | 期刊特定 AI 使用声明 |

### 快速模式选择指南

| 你的情况 | 推荐模式 |
|----------|---------|
| 从零开始有明确 RQ | `full` |
| 需要写作前规划帮助 | `plan` |
| 只需要一个大纲 | `outline-only` |
| 有草稿，收到审查反馈 | `revision` |
| 有非结构化审稿意见 | `revision-coach` |
| 只需要摘要 | `abstract-only` |
| 需要检查/修复引用 | `citation-check` |
| 需要转换格式或引用风格 | `format-convert` |
| 需要系统文献综述论文 | `lit-review` |
| 需要期刊 AI 使用声明 | `disclosure` |

不确定？先用 `plan`——它会一步一步引导你。

---

## 支持论文结构

- IMRaD（实证研究）
- 主题式文献综述
- 理论分析
- 案例研究
- 政策简报
- 会议论文

## 支持引用格式

- APA 7.0（默认）
- Chicago（Notes 与 Author-Date）
- MLA 9
- IEEE
- Vancouver

## 输出格式

### 三种生成路径（从快到强）

| 路径 | 格式 | 依赖 | 适用场景 |
|------|------|------|---------|
| **python-docx 直接生成** | `.docx` | `python-docx`（已就绪，零安装） | 标准学术论文，APA/MLA 格式 |
| **Pandoc 批量转换** | `.docx` / `.pdf` / `.tex` | Pandoc（可选安装） | 复杂格式、引用处理、模板定制 |
| **Markdown 原生** | `.md` | 无 | 草稿阶段、GitHub/博客发布 |

### 路径 1：python-docx 直接生成（推荐，已就绪）

`python-docx` 可生成标准学术论文所需的全部元素：

```python
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn

def create_academic_paper(title, abstract, sections, references, 
                          citation_style="APA 7.0", bilingual=False):
    """生成学术论文 DOCX"""
    doc = Document()
    
    # 全局样式
    style = doc.styles['Normal']
    font = style.font; font.name = 'Times New Roman'; font.size = Pt(12)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')  # 中文字体
    pf = style.paragraph_format
    pf.line_spacing = 2.0  # 双倍行距 (APA)
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(1.27)  # 首行缩进
    
    # 标题页
    h = doc.add_heading(title, level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # 摘要（150-250 词）
    doc.add_heading('Abstract', level=2)
    doc.add_paragraph(abstract)
    
    if bilingual:
        doc.add_heading('摘要', level=2)
        doc.add_paragraph(chinese_abstract)
    
    # 正文各节
    for sec_title, sec_body in sections:
        doc.add_heading(sec_title, level=2)
        for para in sec_body.split('\n\n'):
            doc.add_paragraph(para.strip())
    
    # 参考文献
    doc.add_heading('References', level=2)
    for i, ref in enumerate(references, 1):
        p = doc.add_paragraph(f'[{i}] {ref}')
        p.paragraph_format.left_indent = Cm(1.27)  # 悬挂缩进
        p.paragraph_format.first_line_indent = Cm(-1.27)
    
    return doc

# 使用示例
doc = create_academic_paper(
    title="AI Adoption in Higher Education Quality Assurance",
    abstract="This paper examines...",
    sections=[("Introduction", "..."), ("Methodology", "..."), ("Results", "...")],
    references=["Smith, J. (2024). ...", "Lee, K. (2023). ..."]
)
doc.save('paper.docx')
```

### 路径 2：Pandoc 转换（已安装 ✅）

Pandoc 3.6.4 已安装至 `~/.workbuddy/binaries/pandoc/pandoc.exe`，可直接使用：

```bash
# Pandoc 路径（WorkBuddy 环境）
PANDOC="$HOME/.workbuddy/binaries/pandoc/pandoc.exe"

# Markdown → DOCX（基础转换）
"$PANDOC" input.md -o output.docx

# Markdown → DOCX（完整学术格式）
"$PANDOC" paper.md -o paper.docx \
    --from markdown+smart \
    --citeproc \
    --bibliography=refs.bib \
    --csl=apa.csl

# 使用 Pandoc + Tectonic 生成 PDF（Markdown → LaTeX → PDF）
"$PANDOC" paper.md -o paper.tex --standalone \
    -V documentclass=article \
    -V CJKmainfont='Noto Serif CJK SC'
"$HOME/.workbuddy/binaries/tectonic/tectonic.exe" paper.tex
```

> **路径注意事项**：Pandoc 是 Windows 原生程序，文件路径需使用 `C:/Users/...` 格式（不能用 Git Bash 的 `/c/Users/...`）。在 WorkBuddy 中生成文件前，先用 `${HOME}` 获取用户目录再拼接完整 Windows 路径。

### 其他平台安装 Pandoc

```bash
winget install JohnMacFarlane.Pandoc              # Windows（非 WorkBuddy 环境）
brew install pandoc                               # macOS
sudo apt-get install pandoc                       # Linux
```

### 路径 3：LaTeX → PDF 编译（已安装 ✅）

Tectonic 0.15.0 已安装至 `~/.workbuddy/binaries/tectonic/tectonic.exe`。Tectonic 是零配置的 LaTeX 引擎，自动下载缺失宏包：

```bash
# Tectonic 路径（WorkBuddy 环境）
TECTONIC="$HOME/.workbuddy/binaries/tectonic/tectonic.exe"

# LaTeX 源文件 → PDF（单命令完成）
"$TECTONIC" paper.tex

# Tectonic 自动处理：
# - 首次编译时自动下载所需字体和宏包
# - 智能重编译（仅必要时）
# - 输出 PDF 到同目录
```

### 路径 4：Markdown 原生输出

草稿/审阅阶段首选，方便版本控制和协作。学术 Markdown 支持：
- 标题层级（H1-H6）
- 表格、公式（LaTeX）
- 脚注 `[^1]`
- 引用块、代码块
- YAML frontmatter（元数据）

```markdown
---
title: "Paper Title"
author: "Author Name"
date: "2026-06-06"
bibliography: refs.bib
csl: apa.csl
---

# Abstract
...

# Introduction
...
```

### 生成策略

Phase 7（格式化）执行顺序：
1. 先输出 Markdown（永久保留，版本控制）
2. 用 `python-docx` 生成 DOCX（APA 格式，包含中文字体）
3. 用 Pandoc 生成参考格式化版本（如 BibTeX 引用处理）
4. 询问用户是否需要 LaTeX/PDF（如需要，用 Tectonic 编译，路径 `~/.workbuddy/binaries/tectonic/tectonic.exe`）

---

## Plan 模式：逐章引导式规划

苏格拉底式模式，逐章引导用户规划论文。5 步对话：
1. 范围确定 → 2. 文献定位 → 3. 论证框架 → 4. 结构设计 → 5. 逐章规划

最终输出包含完整的逐章计划 + 论文章节蓝图。

### 收敛信号
满足以下任意条件时主动建议结束：
1. 所有章节已完成规划
2. 用户表达了"已准备好"的信号
3. 主论证的结构连贯性得分 ≥ 8/10

---

## Handoff 协议

`intake_agent` 自动检测来自 `academic-deep-research` 的材料（RQ 简报/文献目录/综合报告/INSIGHT 集合），并跳过冗余步骤。

---

## 引用验证：三索引直接 API 交叉三角验证（arXiv 由 OpenAlex 覆盖）

论文写作阶段的引用验证使用与深度研究相同的三索引直接 API 方案：

### 三个免费公开 API

| # | API | Endpoint | Key 要求 | 状态 |
|---|-----|---------|---------|------|
| 1 | OpenAlex | `api.openalex.org/works` | 完全免费 | ✅ 主索引（含 arXiv 预印本） |
| 2 | CrossRef | `api.crossref.org/works` | 无需 key | ✅ DOI 权威验证 |
| 3 | Semantic Scholar | `api.semanticscholar.org/graph/v1/paper/search` | 免费（可选 key 提速） | ⚠️ 限流自动退避 |

> arXiv 直连 API 当前不可用（DNS 劫持），但 OpenAlex 已完整索引 arXiv 预印本，覆盖无损失。

验证方式：使用 Python `requests` 库 + Bash 工具直接调用上述 API。详见 `academic-deep-research` Skill 中的完整 Python 验证脚本。

### 终稿前全量验证（citation-check 模式）

提交终稿前，对参考文献列表执行 **100% 覆盖** 的三 API 交叉验证：

```
所有引用逐条检查
    ↓
OpenAlex  +  CrossRef  +  Semantic Scholar
    ↓                    └─ arXiv 由 OpenAlex 覆盖
交叉汇总 → 三角验证判定
    ↓
┌─ 3/3 确认 → VERIFIED ✅
├─ 2/3 确认 → PARTIAL  ⚠️
├─ 1/3 确认 → UNMATCHED 🚨
└─ 0/3 确认 → NOT_FOUND ❌ 必须删除或替换
```

### 引用完整性清单

论文终稿时执行以下验证：

- [ ] 每条参考文献在 ≥1 个 API 中有记录
- [ ] 文中引用 ↔ 参考文献列表 100% 匹配（零孤立引用）
- [ ] 所有 DOI 已验证（CrossRef API 查证）
- [ ] 作者名拼写、出版年份、期刊名确认正确
- [ ] 无预印本被冒充为已发表论文
- [ ] 无掠夺性期刊来源
- [ ] 引用时效评估（≥10 年的来源标注理由）

### 污染检测信号

同 3 级污染信号系统：`CONTAMINATED-COVERAGE-NOISE` → `PARTIAL-UNMATCH` → `TRIANGULATION-UNMATCHED`

### 会话内缓存

同一会话内缓存首次 API 验证结果。用户可随时说"清除引用缓存"。

⚠️ **铁律**：任何在终稿中未被 ≥1 个 API 验证通过的引用，必须从参考文献列表中移除。

---

## 声明完整性验证（Claim-Audit）

论文写作完成后，终稿前执行声明级别验证（从 ARS v3.8 转化）：

### 声明-引用对齐检查

对论文中的每条核心声明（≥10 条或 30%），验证其引用来源是否确实支持该声明：

```
每条声明 → 定位引用来源 → 检索原文/摘要 → LLM 判断对齐
    ↓
4 类结果：
  ✅ SUPPORTED     — 引用支持声明
  ⚠️ LOW-WARN     — 付费墙/无法获取全文（不严重）
  🚨 HIGH-WARN    — 引用与声明不一致（可能伪造）
  ❌ ANCHORLESS   — 声明无任何引用出处
```

⚠️ **铁律**：任何 HIGH-WARN 声明必须修正或移除后方可终稿输出。

### 时间完整性规则（Temporal Verification）

| 检查 | 规则 |
|------|------|
| P1 运算 | 数值自洽性检查（如 mean/SD/range 是否数学上可能） |
| P2 时代 | "Smith 2020 讨论了 2023 政策" → 🚨 时间错位 |
| P3 比较 | "before/after" 的时间顺序是否正确？ |
| P4 因果 | 因果声明必须因在果之前 |
| P5 指示 | "recently" = ≤5 年 "historically" = ≥20 年 |

### Material Passport 消费

如上游（`academic-deep-research` / `academic-pipeline`）提供了 `passport.yaml`：

- 读取 `literature_corpus[]` 字段中的预筛选文献
- 将其纳入 Phase 1 文献检索的起点
- corpus 文献与外部检索结果使用相同纳入/排除标准（铁律：无权宜处理）
- 输出 `passport.yaml` 时追加写作阶段的验证结果

---

## L3 Citation Locator — 三层引用锚定协议

论文中每条引用附带到来源的具体位置标记，使声明验证从"引用存在"升级到"引用如实"。

### 三层引用体系

```
L1（基础）：   每句声明有引用 → "AI 提高教学质量" [Smith 2024]
L2（结构）：   引用定位到来源章节 → [Smith 2024, § Methodology]
L3（锚定）：   引用定位到具体位置 → [Smith 2024, p.47, §4.2, ¶3]
```

### L3 锚定标记格式

在 Markdown 正文中，每条引用声明使用 HTML 注释标记：

```markdown
<!--ref:smith2024-->AI 显著提高了学生参与度<!--/ref-->
<!--anchor:page:47--><!--anchor:section:4.2--><!--anchor:paragraph:3-->
```

锚定类型：

| 类型标记 | 含义 | 优先级 |
|---------|------|:--:|
| `<!--anchor:quote:text-->` | 直接引用原文 | 最高 |
| `<!--anchor:page:N-->` | 来源页码 | 高 |
| `<!--anchor:section:name-->` | 来源章节 | 中 |
| `<!--anchor:paragraph:N-->` | 来源段落 | 中 |
| `<!--anchor:none-->` | 无具体定位（仅 L1） | 最低 |

### 写作阶段执行

draft_writer_agent 为每条关键声明附加 L3 锚定：

1. 声明写作 → 标记 `<!--ref:slug-->`
2. 追溯来源 → 查找引用出处（章节/页码/段落）
3. 附加锚定 → `<!--anchor:kind:value-->`
4. 无精确出处的声明 → `<!--anchor:none-->`（标记为低信心）

### 终稿 L3 覆盖检查

Phase 7 格式输出前检查：

- [ ] 每条声明 ≥ L1（有引用标记）
- [ ] 核心声明 ≥ L2（定位到章节）
- [ ] 关键数据声明 = L3（定位到页码/段落）
- [ ] `<!--anchor:none-->` 数量占比 ≤ 20%

### 5 格最终器矩阵（Finalizer Matrix）

终稿格式化器根据 L3 级别决定处理方式：

| L3 状态 | 声明类型 | 处理 |
|---------|---------|------|
| L3 quote | 直接引用 | ✅ 保留，标记引用置信度=高 |
| L3 page/section | 有定位的复述 | ✅ 保留，标记引用置信度=中 |
| L3 paragraph | 段落级引用 | ✅ 保留，建议用户复核 |
| L3 none | 无定位 | ⚠️ 标记为低置信度，提示用户核实 |
| NO-LOCATOR | 无引用标记 | ❌ 禁止输出（触发 REFUSE 规则） |

### 与 Claim-Audit 协同

L3 锚定是 Claim-Audit 的基础设施——审计时从 `<!--anchor:page:47-->` 直达来源的对应位置，无需全文检索。

⚠️ **铁律**：任何声明如仅有 L1 标记（无 L2/L3 锚定），在终稿引用验证中标记为 UNMATCHED-LOCATOR，不计入 VERIFIED 引用。

---

## 反模式（Anti-Patterns）

| # | 反模式 | 正确做法 |
|---|--------|---------|
| 1 | **AI 典型高频词汇** | 使用学科特定词汇 |
| 2 | **破折号滥用** | 每页不超过 2 个破折号 |
| 3 | **废话开头** | 直接以声明或发现开头 |
| 4 | **段落长度统一** | 自然变化（2-8 句） |
| 5 | **⚠️ 铁律：伪造引用** | 每条引用必须通过三 API 交叉验证 |
| 6 | **谄媚式修订** | 有证据支持时使用 REVIEWER_DISAGREE 状态 |
| 7 | **修订中的范围蔓延** | 修订只处理审稿人关注的问题 |
| 8 | **忽略失败路径** | 检查失败场景并采取相应行动 |

---

## 质量标准

### 写作质量
1. 每个声明必须有引用或由论文自身数据支持
2. **零引用孤立**——文中引用 ↔ 参考文献列表必须精确匹配
3. 语域一致——适合学科
4. 逻辑流畅——段落和章节间过渡清晰
5. 字数符合——目标 ±10%

### 必包含项
⚠️ **铁律**：每篇论文必须包含：数据可用性声明、伦理声明、作者贡献（CRediT）、利益冲突声明、基金致谢、AI 使用声明、局限性部分

### 引用质量
- 引用格式 100% 合规
- ⚠️ **铁律**：有 DOI 的来源必须包含 DOI；每条引用必须通过三 API 交叉验证
- 时效性：标注 10 年以上的来源（除非是奠基性作品）
- 自引比例：标注 >15% 的情况

---

## 输出语言

跟随用户语言。学术术语保留英文。始终提供双语摘要（中+英）。

---

## 来源

本 Skill 基于 [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills) 的 `academic-paper` Skill（v3.2.0）转化，原作者 Cheng-I Wu。遵循 CC-BY-NC 4.0 许可。
