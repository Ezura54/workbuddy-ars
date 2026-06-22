---
template: literature_matrix
version: "1.0"
purpose: "文献矩阵 — bibliography_agent/synthesis_agent 使用，用于系统化文献对比"
---

# 文献矩阵

**研究问题**: {{RESEARCH_QUESTION}}  
**日期**: {{DATE}}  
**纳入文献数**: {{N_INCLUDED}}

---

## 矩阵

| # | 作者(年) | 研究设计 | 样本 | 主要发现 | 效应量 | 证据层级 | 质量评分 | 主题标签 |
|---|----------|:--:|:--:|----------|:--:|:--:|:--:|------|
| 1 | {{CITE_1}} | {{DESIGN_1}} | N={{N1}} | {{FINDING_1}} | {{ES1}} | {{LEVEL_1}} | {{QUALITY_1}} | {{TAG_1}} |
| 2 | {{CITE_2}} | {{DESIGN_2}} | N={{N2}} | {{FINDING_2}} | {{ES2}} | {{LEVEL_2}} | {{QUALITY_2}} | {{TAG_2}} |
| 3 | {{CITE_3}} | {{DESIGN_3}} | N={{N3}} | {{FINDING_3}} | {{ES3}} | {{LEVEL_3}} | {{QUALITY_3}} | {{TAG_3}} |

---

## 证据层级分布

```
I     系统综述/元分析     {{I_COUNT}} 篇 ({{I_PCT}}%)
II    RCT                 {{II_COUNT}} 篇 ({{II_PCT}}%)
III   队列研究             {{III_COUNT}} 篇 ({{III_PCT}}%)
IV    病例对照             {{IV_COUNT}} 篇 ({{IV_PCT}}%)
V     横断面研究           {{V_COUNT}} 篇 ({{V_PCT}}%)
VI    病例系列/报告        {{VI_COUNT}} 篇 ({{VI_PCT}}%)
VII   专家意见             {{VII_COUNT}} 篇 ({{VII_PCT}}%)
```

## 主题聚类

| 主题 | 文献 | 共识度 |
|------|------|:--:|
| {{TOPIC_1}} | {{TOPIC_1_CITATIONS}} | {{TOPIC_1_CONSENSUS}} |
| {{TOPIC_2}} | {{TOPIC_2_CITATIONS}} | {{TOPIC_2_CONSENSUS}} |

## 矛盾识别

| 矛盾 | 支持方 | 反对方 | 可能原因 |
|------|--------|--------|---------|
| {{CONTRADICTION_1}} | {{PRO_1}} | {{CON_1}} | {{CAUSE_1}} |

## 知识空白

1. {{GAP_1}} — {{GAP_1_RATIONALE}}
2. {{GAP_2}} — {{GAP_2_RATIONALE}}
