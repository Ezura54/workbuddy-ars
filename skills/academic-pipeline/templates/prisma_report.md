---
template: prisma_report
purpose: "PRISMA 2020 系统综述报告 — 完整 27 项清单"
---

# {{TITLE}} — 系统综述

**注册**: {{REGISTRATION}} | **日期**: {{DATE}}

---

## PRISMA 2020 清单

| # | 条目 | 内容 |
|---|------|------|
| 1 | 标题 | {{TITLE_CHECK}} |
| 2 | 摘要 | 结构化摘要（背景/目标/方法/结果/结论/注册） |
| 3 | 背景/理由 | {{RATIONALE}} |
| 4 | 目标 | {{OBJECTIVES}} |
| 5 | 纳入标准 | {{ELIGIBILITY}} |
| 6 | 信息来源 | {{DATABASES}} ({{N_DATABASES}} 数据库 + 灰色文献) |
| 7 | 检索策略 | {{SEARCH_STRATEGY}} |
| 8 | 筛选方法 | {{SCREENING_METHOD}} ({{N_REVIEWERS}} 审核) |
| 9 | 数据提取 | {{EXTRACTION_METHOD}} |
| 10 | 提取数据项 | {{EXTRACTED_ITEMS}} |
| 11 | 偏倚风险评估 | {{ROB_TOOLS}} |
| 12 | 效应量 | {{EFFECT_METRICS}} |
| 13 | 综合方法 | {{SYNTHESIS_METHOD}} |
| 14 | 发表偏倚 | {{PUB_BIAS_METHOD}} |
| 15 | 确定性评价 | {{CERTAINTY}} (GRADE) |

## PRISMA 流程图

```
检索
  ├─ 数据库检索 (n={{DB_HITS}})
  └─ 其他来源 (n={{OTHER_HITS}})
       ↓
  去重后 (n={{AFTER_DEDUP}})
       ↓
  标题/摘要筛选 (n={{TITLE_SCREENED}})
       ↓ 排除 (n={{TITLE_EXCLUDED}})
  全文评估 (n={{FULL_TEXT}})
       ↓ 排除 (n={{FT_EXCLUDED}}, 原因: {{FT_REASONS}})
  纳入定性综合 (n={{QUAL_SYNTH}})
       ↓
  纳入定量综合 (n={{QUANT_SYNTH}})
```

## 结果

| 指标 | 数值 |
|------|:---:|
| 纳入研究总数 | {{N_INCLUDED}} |
| 样本量范围 | {{MIN_N}} - {{MAX_N}} |
| 年份范围 | {{MIN_YEAR}} - {{MAX_YEAR}} |
| 国家分布 | {{COUNTRIES}} |

## 偏倚风险评估

| 偏倚域 | 低风险 % | 高风险 % | 不确定 % |
|--------|:--:|:--:|:--:|
| 随机序列生成 | {{RSG_LOW}}% | {{RSG_HIGH}}% | {{RSG_UNC}}% |
| 分配隐藏 | {{AC_LOW}}% | {{AC_HIGH}}% | {{AC_UNC}}% |
| 盲法 | {{BL_LOW}}% | {{BL_HIGH}}% | {{BL_UNC}}% |
| 不完整结局 | {{IO_LOW}}% | {{IO_HIGH}}% | {{IO_UNC}}% |
| 选择性报告 | {{SR_LOW}}% | {{SR_HIGH}}% | {{SR_UNC}}% |

## 元分析结果 (如适用)

| 结局 | k | N | 效应量 | 95% CI | I² | p |
|------|:--:|:--:|:--:|------|:--:|:--:|
| {{OUTCOME_1}} | {{K1}} | {{N1}} | {{ES1}} | [{{CI_L1}}, {{CI_U1}}] | {{I2_1}}% | {{P1}} |
| {{OUTCOME_2}} | {{K2}} | {{N2}} | {{ES2}} | [{{CI_L2}}, {{CI_U2}}] | {{I2_2}}% | {{P2}} |

## GRADE 确定性评价

| 结局 | 初始 | 偏倚风险 | 不一致 | 间接性 | 不精确 | 发表偏倚 | 最终 |
|------|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| {{O1}} | 高 | -1 | 0 | 0 | -1 | 0 | 中 |

## 讨论

### 主要发现
{{MAIN_FINDINGS_SUMMARY}}

### 与现有综述对比
{{COMPARISON_WITH_PRIOR_REVIEWS}}

### 局限性
1. {{LIMITATION_1}}
2. {{LIMITATION_2}}

### 结论
{{CONCLUSIONS}}

## 基金
{{FUNDING}}

## 利益冲突
{{COI}}

---

*PRISMA 2020 清单完成度: {{CHECKLIST_COMPLETION}}/27*
