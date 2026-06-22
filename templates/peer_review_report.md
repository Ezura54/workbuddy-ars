---
template: peer_review_report
version: "1.0"
purpose: "同行评审报告 — 每位审稿人使用此模板撰写审查意见"
---

# 同行评审报告

## 审稿人信息
- **审稿人角色**: {{REVIEWER_ROLE}}  <!-- 主编 / 方法论评审 / 领域评审 / 跨学科评审 / 魔鬼代言人 -->
- **专业领域**: {{EXPERTISE}}
- **审稿日期**: {{REVIEW_DATE}}
- **审稿模式**: {{REVIEW_MODE}}  <!-- full / re-review / quick / methodology-focus / guided / calibration -->

---

## 总体评价

**推荐决定**: {{DECISION}}  <!-- Accept / Minor Revision / Major Revision / Reject -->

**总体评分**: {{OVERALL_SCORE}}/100

| 维度 | 得分 | 权重 | 加权 |
|------|:--:|:--:|:--:|
| 原创性 | {{ORIGINALITY}}/20 | 20% | {{}} |
| 方法严谨性 | {{RIGOR}}/25 | 25% | {{}} |
| 证据充分性 | {{EVIDENCE}}/25 | 25% | {{}} |
| 论证连贯性 | {{COHERENCE}}/15 | 15% | {{}} |
| 写作质量 | {{WRITING}}/15 | 15% | {{}} |
| **总计** | — | 100% | **{{TOTAL}}** |

---

## 优点 (Strengths)

1. {{STRENGTH_1}}  
   *出处: {{SOURCE_1}}*  <!-- 具体段落/页码 -->

2. {{STRENGTH_2}}  
   *出处: {{SOURCE_2}}*

3. {{STRENGTH_3}}  
   *出处: {{SOURCE_3}}*

---

## 缺点 (Weaknesses)

### CRITICAL（阻断级 — 必须解决）

| # | 问题 | 位置 | 建议修复 |
|---|------|------|---------|
| C1 | {{CRITICAL_1}} | {{LOC_C1}} | {{FIX_C1}} |
| C2 | {{CRITICAL_2}} | {{LOC_C2}} | {{FIX_C2}} |

### MAJOR（重要 — 强烈建议解决）

| # | 问题 | 位置 | 建议修复 |
|---|------|------|---------|
| M1 | {{MAJOR_1}} | {{LOC_M1}} | {{FIX_M1}} |
| M2 | {{MAJOR_2}} | {{LOC_M2}} | {{FIX_M2}} |

### MINOR（可选 — 改善建议）

| # | 问题 | 位置 | 建议 |
|---|------|------|------|
| m1 | {{MINOR_1}} | {{LOC_m1}} | {{SUGGESTION_m1}} |

---

## 逐节详细意见

### 摘要
{{ABSTRACT_COMMENT}}

### 引言
{{INTRODUCTION_COMMENT}}

### 方法
{{METHOD_COMMENT}}

### 结果
{{RESULTS_COMMENT}}

### 讨论
{{DISCUSSION_COMMENT}}

### 参考文献
{{REFERENCES_COMMENT}}

---

## [仅魔鬼代言人] 附加报告

### 最强反方论证
{{STRONGEST_COUNTER_ARGUMENT}}  
*(200-300 词)*

### 被忽略的替代解释
1. {{ALTERNATIVE_1}}
2. {{ALTERNATIVE_2}}

### 缺失的利益相关者视角
{{MISSING_STAKEHOLDERS}}

### 观察（非缺陷）
{{OBSERVATIONS}}

---

*审稿人签名: {{REVIEWER_SIGNATURE}}*  
*本报告基于提供的稿件内容。所有意见均指向具体段落/数据。*
