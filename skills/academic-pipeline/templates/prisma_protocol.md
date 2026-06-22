---
template: prisma_protocol
purpose: "PRISMA 2020 系统综述协议 — 在检索开始前注册"
---

# PRISMA 2020 系统综述协议

**注册**: PROSPERO ID {{PROSPERO_ID}} | **日期**: {{DATE}}

---

## 1. 综述信息
- **标题**: {{TITLE}}
- **综述类型**: {{TYPE}} (干预/诊断/预后/病因/定性)

## 2. 研究问题 (PICO/PECO)
- **P**opulation: {{POPULATION}}
- **I**ntervention/Exposure: {{INTERVENTION}}
- **C**omparison: {{COMPARISON}}
- **O**utcome: {{OUTCOMES}}

## 3. 检索策略
- **数据库**: {{DATABASES}} (PubMed, Web of Science, Scopus, etc.)
- **灰色文献**: {{GREY_LIT_SOURCES}}
- **检索式**: 
```
{{SEARCH_STRING}}
```
- **检索日期**: {{SEARCH_DATE}}
- **语言限制**: {{LANGUAGE_RESTRICTION}}
- **日期限制**: {{DATE_RESTRICTION}}

## 4. 纳入/排除标准
| 标准 | 纳入 | 排除 |
|------|------|------|
| 研究设计 | {{INC_DESIGN}} | {{EXC_DESIGN}} |
| 人群 | {{INC_POP}} | {{EXC_POP}} |
| 干预 | {{INC_INT}} | {{EXC_INT}} |
| 结局 | {{INC_OUT}} | {{EXC_OUT}} |

## 5. 筛选流程
1. 去重
2. 标题/摘要筛选 ({{N_REVIEWERS}} 名独立审核)
3. 全文筛选
4. 分歧仲裁: {{ARBITRATION_METHOD}}

## 6. 数据提取
- 提取项: {{EXTRACTION_ITEMS}}
- 提取表: 见附件

## 7. 偏倚风险评估
- RCT: Cochrane RoB 2
- 非随机: ROBINS-I
- 诊断: QUADAS-2

## 8. 综合方法
- [ ] 定量综合（元分析）: {{META_ANALYSIS_PLAN}}
  - 效应量: {{EFFECT_METRIC}}
  - 模型: {{MODEL}} (固定/随机)
  - 异质性: I² > {{HETEROGENEITY_THRESHOLD}}% → 亚组分析
- [ ] 叙述性综合: {{NARRATIVE_PLAN}}

## 9. 发表偏倚
- 漏斗图 (≥10 项研究)
- Egger 检验

---

*协议修改记录:*
| 日期 | 修改内容 | 理由 |
|------|---------|------|
