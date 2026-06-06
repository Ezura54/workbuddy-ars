---
template: editorial_decision
version: "1.0"
purpose: "编辑决定函 — editorial_synthesizer 综合 5 份审查报告后输出"
---

# 编辑决定函

**期刊**: {{JOURNAL_NAME}}  
**稿件编号**: {{MANUSCRIPT_ID}}  
**决定日期**: {{DECISION_DATE}}

---

## 编辑决定

**决定**: {{DECISION}}  <!-- Accept / Minor Revision / Major Revision / Reject -->

**理由摘要**: {{DECISION_RATIONALE}}

---

## 审稿共识

### 共识优点
1. {{CONSENSUS_STRENGTH_1}} *(同意审稿人数: {{N}})*
2. {{CONSENSUS_STRENGTH_2}} *(同意审稿人数: {{N}})*

### 共识缺陷
1. {{CONSENSUS_WEAKNESS_1}} *(同意审稿人数: {{N}})*
2. {{CONSENSUS_WEAKNESS_2}} *(同意审稿人数: {{N}})*

### 争议点
| 争议 | 正方 | 反方 | 编辑仲裁 |
|------|------|------|---------|
| {{DISPUTE_1}} | {{FOR_1}} | {{AGAINST_1}} | {{ARBITRATION_1}} |

---

## 修订路线图

如决定为 Minor/Major Revision，请按以下优先级处理：

### 🔴 优先级 1（必须修改 — 阻断级）
1. **{{P1_ISSUE_1}}** — {{P1_DETAIL_1}}  *来源: {{P1_SOURCE_1}}*
2. **{{P1_ISSUE_2}}** — {{P1_DETAIL_2}}  *来源: {{P1_SOURCE_2}}*

### 🟡 优先级 2（强烈建议）
1. {{P2_ISSUE_1}} — {{P2_DETAIL_1}}  *来源: {{P2_SOURCE_1}}*
2. {{P2_ISSUE_2}} — {{P2_DETAIL_2}}  *来源: {{P2_SOURCE_2}}*

### 🟢 优先级 3（建议）
1. {{P3_ISSUE_1}} — {{P3_DETAIL_1}}

---

## 魔鬼代言人特别标注

⚠️ 魔鬼代言人提出以下 **CRITICAL** 问题，必须在修订中回应：

{{DA_CRITICAL_ISSUES}}

---

## 审稿人配置

| 审稿人 | 角色 | 评分 |
|--------|------|:--:|
| {{R1_NAME}} | {{R1_ROLE}} | {{R1_SCORE}}/100 |
| {{R2_NAME}} | {{R2_ROLE}} | {{R2_SCORE}}/100 |
| {{R3_NAME}} | {{R3_ROLE}} | {{R3_SCORE}}/100 |
| {{DA_NAME}} | Devil's Advocate | — |

**综合评分**: {{COMPOSITE_SCORE}}/100 *(中位数，排除极端值)*

---

## 统计

- **审稿人人数**: {{NUM_REVIEWERS}}
- **共识率**: {{CONSENSUS_RATE}}%
- **CRITICAL 问题数**: {{NUM_CRITICAL}}
- **MAJOR 问题数**: {{NUM_MAJOR}}
- **修订截止日期**: {{REVISION_DEADLINE}}

---

*主编签名: {{EIC_SIGNATURE}}*
