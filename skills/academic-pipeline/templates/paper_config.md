---
template: paper_config
version: "1.0"
purpose: "论文配置记录 — 写作前由 intake_agent 填写，用户确认后锁定"
---

# 论文配置记录

## 基础信息
- **论文标题**: {{TITLE}}
- **论文类型**: {{PAPER_TYPE}}  <!-- IMRaD / 文献综述 / 理论分析 / 案例研究 / 政策简报 / 会议论文 -->
- **学科领域**: {{FIELD}}
- **目标期刊**: {{TARGET_JOURNAL}}  <!-- 可选，用于格式适配 -->
- **目标层级**: {{JOURNAL_TIER}}  <!-- Q1 / Q2 / Q3 / Q4 / 会议 / 预印本 -->

## 格式设置
- **引用格式**: {{CITATION_STYLE}}  <!-- APA 7.0 (默认) / Chicago / MLA / IEEE / Vancouver -->
- **输出格式**: {{OUTPUT_FORMATS}}  <!-- MD / DOCX / LaTeX / PDF -->
- **写作语言**: {{LANGUAGE}}  <!-- 中文 / English / 双语 -->
- **目标字数**: {{WORD_COUNT}}  <!-- 含参考文献 -->

## 内容约束
- **论文结构**: {{STRUCTURE}}  <!-- 各章节标题及字数分配 -->
- **特殊要求**: {{SPECIAL_REQS}}  <!-- 数据可用性声明 / 伦理声明 / 利益冲突 / 基金致谢 -->
- **AI 披露要求**: {{AI_DISCLOSURE}}  <!-- 期刊特定 AI 使用声明格式 -->

## 状态追踪
- **配置日期**: {{CONFIG_DATE}}
- **确认状态**: [ ] 用户已确认

---
*此模板由 intake_agent 自动填充，用户审核后锁定。修改将触发重新确认。*
