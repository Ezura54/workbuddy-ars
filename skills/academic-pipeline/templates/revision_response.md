---
template: revision_response
version: "1.0"
purpose: "修订回复模板 — 作者逐条回复审稿意见 (R→A→C 格式: Reviewer → Author → Check)"
---

# 修订回复

**稿件**: {{TITLE}}  
**修订轮次**: {{ROUND}}/2  
**提交日期**: {{SUBMISSION_DATE}}

---

## 修订摘要

**主要改动**:
1. {{MAJOR_CHANGE_1}}
2. {{MAJOR_CHANGE_2}}
3. {{MAJOR_CHANGE_3}}

**评分变化追踪**:

| 维度 | 初稿 | 修订 | 变化 |
|------|:--:|:--:|:--:|
| 原创性 | {{ORIG_BEFORE}} | {{ORIG_AFTER}} | {{ORIG_DELTA}} |
| 方法严谨性 | {{RIGOR_BEFORE}} | {{RIGOR_AFTER}} | {{RIGOR_DELTA}} |
| 证据充分性 | {{EVID_BEFORE}} | {{EVID_AFTER}} | {{EVID_DELTA}} |
| 论证连贯性 | {{COH_BEFORE}} | {{COH_AFTER}} | {{COH_DELTA}} |
| 写作质量 | {{WRIT_BEFORE}} | {{WRIT_AFTER}} | {{WRIT_DELTA}} |

⚠️ 退步维度: {{REGRESSIONS}}

---

## 逐条回复

### 审稿人 1 — {{R1_NAME}} ({{R1_ROLE}})

#### 意见 R1.1 [{{SEVERITY}}]
> {{R1_COMMENT_1}}

**作者回复**: {{AUTHOR_RESPONSE_1}}

**改动**: {{CHANGE_1}} *(位置: {{LOCATION_1}})*

**状态**: [ ] 待验证

---

#### 意见 R1.2 [{{SEVERITY}}]
> {{R1_COMMENT_2}}

**作者回复**: {{AUTHOR_RESPONSE_2}}

**改动**: {{CHANGE_2}} *(位置: {{LOCATION_2}})*

**状态**: [ ] 待验证

---

### 审稿人 2 — {{R2_NAME}} ({{R2_ROLE}})

*(同上格式)*

---

### 魔鬼代言人 — DA

#### 意见 DA.1 [CRITICAL]
> {{DA_COMMENT_1}}

**作者回复**: {{AUTHOR_RESPONSE_DA1}}

**改动**: {{CHANGE_DA1}} *(位置: {{LOCATION_DA1}})*

**状态**: [ ] 需在再审中独立验证

---

## 未采纳的意见

| # | 意见 | 未采纳理由 |
|---|------|-----------|
| {{REJECT_1}} | {{REJECT_REASON_1}} |

---

## 再审检查清单

再审审稿人逐项检查：

| 审稿意见 ID | 已验证？ | 再审意见 |
|:-----------|:--:|------|
| R1.1 | [ ] | {{REVIEW_CHECK_1}} |
| R1.2 | [ ] | {{REVIEW_CHECK_2}} |
| DA.1 | [ ] | {{REVIEW_CHECK_DA}} |

---

*作者签名: {{AUTHOR_SIGNATURE}}*
