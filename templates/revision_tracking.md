---
template: revision_tracking
version: "1.0"
purpose: "修订追踪 — 记录每一轮修改的详细变化"
---

# 修订追踪表

**稿件**: {{TITLE}}  
**修订轮次**: {{ROUND}}/2  
**修订日期**: {{REVISION_DATE}}  
**上一版本哈希**: {{PREVIOUS_HASH}}

---

## 修订摘要

| 指标 | 数值 |
|------|:---:|
| 处理审稿意见数 | {{TOTAL_COMMENTS}} |
| 完全采纳 | {{FULLY_ADDRESSED}} |
| 部分采纳 | {{PARTIALLY_ADDRESSED}} |
| 反驳（REVIEWER_DISAGREE） | {{DISAGREED}} |
| 字数变化 | {{BEFORE_WC}} → {{AFTER_WC}} ({{DELTA_WC}}) |
| 引用变化 | {{BEFORE_REFS}} → {{AFTER_REFS}} |

---

## 逐意见修订追踪

### 审稿人 1 — {{REVIEWER_1}}

#### 意见 #R1.1 [{{SEVERITY}}]
> 原文：{{ORIGINAL_COMMENT}}

**修订状态**: {{STATUS}} <!-- ADDRESSED / PARTIALLY_ADDRESSED / REVIEWER_DISAGREE / DEFERRED -->

**修改位置**: {{LOCATION}} (原第 {{OLD_LINE}} 行 → 新第 {{NEW_LINE}} 行)

**修改前**:
```
{{BEFORE_TEXT}}
```

**修改后**:
```
{{AFTER_TEXT}}
```

**修改说明**: {{RATIONALE}}

---

#### 意见 #R1.2 [{{SEVERITY}}]
<!-- 同上格式，重复所有意见 -->

---

### 魔鬼代言人 — DA

#### 意见 #DA.1 [CRITICAL]
> 原文：{{DA_ORIGINAL_COMMENT}}

**修订状态**: {{STATUS}}

**反驳/回应**: {{DA_RESPONSE}}

---

## 评分轨迹追踪

| 维度 | 初稿 | 第1轮修订 | 第2轮修订 | 趋势 |
|------|:--:|:--:|:--:|:--:|
| 原创性 (20) | {{OR_V1}} | {{OR_V2}} | {{OR_V3}} | {{OR_TREND}} |
| 方法严谨性 (25) | {{MR_V1}} | {{MR_V2}} | {{MR_V3}} | {{MR_TREND}} |
| 证据充分性 (25) | {{ES_V1}} | {{ES_V2}} | {{ES_V3}} | {{ES_TREND}} |
| 论证连贯性 (15) | {{AC_V1}} | {{AC_V2}} | {{AC_V3}} | {{AC_TREND}} |
| 写作质量 (15) | {{WQ_V1}} | {{WQ_V2}} | {{WQ_V3}} | {{WQ_TREND}} |
| **总计** | **{{TOT_V1}}** | **{{TOT_V2}}** | **{{TOT_V3}}** | **{{TOT_TREND}}** |

⚠️ 退步维度: {{REGRESSIONS}} <!-- 任何分数降低的维度 -->

---

## 新增内容

| # | 内容 | 位置 | 原因 |
|---|------|------|------|
| {{NEW_1}} | {{LOC_NEW_1}} | {{REASON_1}} |
| {{NEW_2}} | {{LOC_NEW_2}} | {{REASON_2}} |

---

## 删除内容

| # | 内容 | 原位置 | 原因 |
|---|------|--------|------|
| {{DEL_1}} | {{LOC_DEL_1}} | {{REASON_DEL_1}} |

---

## 未采纳意见及理由

| # | 意见 | 未采纳理由 |
|---|------|-----------|
| {{REJECT_1}} | {{REJECT_REASON_1}} |

---

*追踪生成: {{GENERATED_BY}}*  
*验证状态: [ ] 待再审审稿人验证*
