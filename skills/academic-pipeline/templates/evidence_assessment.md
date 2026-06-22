---
template: evidence_assessment
version: "1.0"  
purpose: "证据评估 — source_verification_agent 使用，对每条来源进行分级评估"
---

# 证据评估报告

**评估日期**: {{ASSESSMENT_DATE}}  
**评估范围**: {{N_SOURCES}} 条来源

---

## 评估标准

| 维度 | 说明 |
|------|------|
| 来源类型 | 期刊论文 / 会议论文 / 预印本 / 灰色文献 / 专著 |
| 发表状态 | 已发表 (同行评审) / 预印本 / 未发表 |
| 出版年份 | {{MIN_YEAR}}-{{MAX_YEAR}} (≥10 年的来源: {{OLD_COUNT}} 条) |
| 掠夺性期刊筛查 | {{PREDATORY_CHECK_METHOD}} |

## 逐条评估

| # | 来源 | 类型 | 发表状态 | 层级 | 掠夺性期刊？ | 利益冲突？ | 评估 |
|---|------|------|:--:|:--:|:--:|:--:|:--:|
| 1 | {{SRC_1}} | {{TYPE_1}} | {{PUB_1}} | {{LEVEL_1}} | {{PRED_1}} | {{COI_1}} | {{ASSESS_1}} |
| 2 | {{SRC_2}} | {{TYPE_2}} | {{PUB_2}} | {{LEVEL_2}} | {{PRED_2}} | {{COI_2}} | {{ASSESS_2}} |

## 排除来源

| # | 来源 | 排除原因 |
|---|------|---------|
| {{EXCL_1}} | {{EXCL_REASON_1}} |
| {{EXCL_2}} | {{EXCL_REASON_2}} |

## API 验证结果

- 通过 OpenAlex 验证: {{OA_VERIFIED}}/{{N_SOURCES}}
- 通过 CrossRef 验证: {{CR_VERIFIED}}/{{N_SOURCES}}
- 通过 Semantic Scholar 验证: {{S2_VERIFIED}}/{{N_SOURCES}}
- 无法验证来源: {{UNVERIFIED_COUNT}} 条 🚨
