---
template: preregistration
purpose: "研究预注册 — 在数据收集前声明假设、方法和分析计划"
---

# 研究预注册

**注册日期**: {{DATE}}  
**注册 ID**: {{REGISTRATION_ID}} (OSF / AsPredicted / ClinicalTrials)  
**状态**: 预注册（数据收集前）

---

## 1. 研究信息
- **标题**: {{TITLE}}
- **作者**: {{AUTHORS}}
- **研究类型**: {{STUDY_TYPE}} (实验/观察/调查/混合)

## 2. 研究问题与假设
- RQ1: {{RQ1}}
  - H1: {{H1}}
- RQ2: {{RQ2}}
  - H2: {{H2}}

## 3. 方法
- **设计**: {{DESIGN}} (被试间/被试内/混合, 单盲/双盲/开放)
- **样本量**: N = {{TARGET_N}} (功效分析: {{POWER}} for d={{ES_MIN}}, α={{ALPHA}})
- **停止规则**: {{STOPPING_RULE}} (固定 N / 序贯分析)
- **排除标准**: {{EXCLUSION_CRITERIA}}

## 4. 变量
| 变量 | 类型 | 测量方式 |
|------|------|---------|
| {{DV_1}} | 因变量 | {{DV_1_MEASURE}} |
| {{IV_1}} | 自变量 | {{IV_1_LEVELS}} 水平: {{IV_1_VALUES}} |
| {{COV_1}} | 协变量 | {{COV_1_MEASURE}} |

## 5. 分析计划
- **主分析**: {{PRIMARY_TEST}} ({{TEST_TYPE}}, α={{ALPHA}})
- **效应量**: {{EFFECT_SIZE_METRIC}}
- **多重比较校正**: {{CORRECTION_METHOD}}
- **缺失数据处理**: {{MISSING_DATA_PLAN}}
- **异常值处理**: {{OUTLIER_PLAN}}

## 6. 预注册与最终分析差异
任何计划与实际分析的不一致将在最终论文中逐项披露。

---

*此预注册将在研究开始前锁定。修改需要添加日期版本并说明理由。*
