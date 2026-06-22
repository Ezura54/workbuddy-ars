---
name: experiment-agent
description: 学术实验执行代理。4 种模式：运行实验(run)、人类研究管理(manage)、统计校验(validate)、实验设计(plan)。支持 Python/R 脚本执行与监控、11 类统计谬误检测、可复现性验证、IRB 伦理检查。可与 academic-pipeline 的 Stage 1→2 之间桥接使用。基于 ARS experiment-agent v1.0 转化。
triggers:
  - 运行实验
  - 跑实验
  - 执行脚本
  - 监控实验
  - 人类研究
  - 问卷调查
  - IRB
  - 伦理审查
  - 统计检验
  - 验证结果
  - 可复现性
  - 重复实验
  - 实验设计
  - 帮我设计实验
  - run experiment
  - execute script
  - monitor experiment
  - human study
  - IRB ethics
  - statistical check
  - verify results
  - reproducibility
  - replicate
  - design experiment
version: "1.0"
status: active
---

# Experiment Agent — 学术实验执行代理

实验执行与验证工具。填补 ARS Pipeline Stage 1（研究）→ Stage 2（写作）之间的实验执行空白。

基于 [ARS experiment-agent v1.0](https://github.com/Imbad0202/experiment-agent) 转化。

### ARS 集成位置

```
Stage 1 研究 → [academic-deep-research] → RQ 简报 + 方法蓝图
    ↓
 [暂停 Pipeline] → [experiment-agent] → 设计 → 执行 → 验证
    ↓
Stage 2 写作 → [academic-paper-writer] → 论文草稿（拿着实验结果）
```

---

## 快速开始

```
运行我的分析：python analysis.py
帮我设计一个 A/B 测试实验
检查这些结果是否可靠：p=0.03, n=30, effect=0.4
验证我的实验能否复现：重新运行 experiment.py 并比较输出
```

---

## 4 种运行模式

| 模式 | 触发 | 功能 |
|------|------|------|
| `run` | "运行实验" / "执行脚本" | 执行 Python/R 代码，实时监控，收集结果 |
| `manage` | "人类研究" / "IRB" | 规划协议、伦理检查、追踪数据收集 |
| `validate` | "检查结果" / "验证" | 统计解读 + 可复现性验证 + 谬误检测 |
| `plan` | "设计实验" / "帮我设计" | 苏格拉底式实验设计对话 |

### 模式选择

```
"运行我的分析：Rscript analysis.R"   → run
"设计一个随机对照试验"               → plan
"检查这些 p 值是否有效"              → validate
"规划人类受试者研究"                 → manage
```

---

## 模式 1：run — 实验执行与监控

### 工作流

```
用户指定脚本
    ↓
1. 预检 → 检查脚本语法、依赖、输入文件
2. 执行 → 运行脚本，实时监控（卡死/崩溃/内存溢出检测）
3. 收集 → 解析输出、捕获错误、保存日志
4. 报告 → 执行状态 + 结果摘要
```

### Python 实验执行

```python
import subprocess, time, signal, sys, json

def run_experiment(script_path, timeout=3600):
    """执行实验脚本并监控"""
    result = {
        'script': script_path,
        'started_at': time.strftime('%Y-%m-%dT%H:%M:%S'),
        'status': 'running',
        'exit_code': None,
        'stdout': '',
        'stderr': '',
        'duration': None,
        'stall_detected': False,
        'crash_recovery': None
    }
    
    start = time.time()
    try:
        proc = subprocess.run(
            [sys.executable, script_path],
            capture_output=True, text=True, timeout=timeout
        )
        result['exit_code'] = proc.returncode
        result['stdout'] = proc.stdout
        result['stderr'] = proc.stderr
        result['status'] = 'completed' if proc.returncode == 0 else 'failed'
    except subprocess.TimeoutExpired:
        result['status'] = 'stalled'
        result['stall_detected'] = True
    except Exception as e:
        result['status'] = 'crashed'
        result['crash_recovery'] = str(e)
    
    result['duration'] = time.time() - start
    result['finished_at'] = time.strftime('%Y-%m-%dT%H:%M:%S')
    
    return result
```

### R 实验执行

本环境已安装 R 4.5.3。通过 `Rscript` 调用：

```bash
# R 实验执行
Rscript analysis.R 2>&1 | tee experiment.log
```

### 安全规则

- ⚠️ **铁律**：只执行用户指定的脚本，绝不自动生成或修改代码
- ⚠️ **铁律**：实验崩溃后绝不自动重试（防止死循环）
- 监控指标：CPU/内存使用（通过 `psutil`）、运行时异常、输出异常

---

## 模式 2：manage — 人类研究管理

### IRB/伦理检查清单

| 检查项 | 标准 |
|--------|------|
| 知情同意 | 参与者是否签署了知情同意书？ |
| 风险最小化 | 风险是否不大于日常生活中的风险？ |
| 隐私保护 | 数据是否去标识化？存储是否安全？ |
| 弱势群体 | 是否涉及儿童/囚犯/精神障碍患者？ |
| 退出机制 | 参与者是否可以随时退出而无不良后果？ |
| 利益冲突 | 研究者是否有未声明的利益冲突？ |
| 数据管理计划 | 数据保留/销毁策略是否明确？ |

### 数据收集追踪

```
研究阶段：□ 伦理批准  □ 招募  □ 数据收集  □ 分析  □ 报告
参与者目标：N=___  已收集：___  （完成率：___%）
退出人数：___  退出原因：___
不良事件：___  归因：□ 与研究相关  □ 与研究无关
```

---

## 模式 3：validate — 统计校验与可复现性

### 11 类统计谬误检测

| # | 谬误 | 检测方法 |
|---|------|---------|
| 1 | **p-hacking** | p 值分布在 0.05 附近是否异常密集？ |
| 2 | **辛普森悖论** | 子组趋势与整体趋势是否相反？ |
| 3 | **幸存者偏差** | 样本是否排除了"失败"案例？ |
| 4 | **伯克森悖论** | 入组标准是否同时影响暴露和结局？ |
| 5 | **多重比较** | 未校正的 p 值数量 > 检验数量？ |
| 6 | **效应量缺失** | 是否只报告了 p 值而没有效应量？ |
| 7 | **HARKing** | 假设是否在结果已知后才提出？ |
| 8 | **选择性报告** | 是否只报告了显著结果？ |
| 9 | **样本量不足** | 事后统计功效是否 < 0.80？ |
| 10 | **伪重复** | 分析单位是否大于随机化单位？ |
| 11 | **因果关系混淆** | 观察性研究是否声称了因果？ |

### 统计校验脚本

```python
import numpy as np
from scipy import stats

def validate_statistics(claimed_p, claimed_effect, n, claimed_test='t-test'):
    """校验统计结果的数学一致性"""
    warnings = []
    
    # 1. p 值范围检查
    if not 0 <= claimed_p <= 1:
        warnings.append(f'p={claimed_p} 超出 [0,1] 范围 — 不可能的值')
    
    # 2. 效应量与样本量的一致性
    if claimed_effect and n:
        min_detectable = 1.96 * np.sqrt(2 / n)  # 粗略估计
        if abs(claimed_effect) > 3 * min_detectable:
            warnings.append(f'效应量 {claimed_effect} 异常大，n={n} 时最小可检测≈{min_detectable:.3f}')
    
    # 3. p 值与效应量的符号一致性
    if claimed_p < 0.05 and claimed_effect and abs(claimed_effect) < 0.1:
        warnings.append(f'p={claimed_p} 显著但效应量 {claimed_effect} 极小 — 可能为 p-hacking')
    
    # 4. 为每个 p 值生成诊断报告
    diagnosis = {
        'severity': 'WARN' if warnings else 'PASS',
        'warnings': warnings,
        'recommendation': '报告效应量 + CI' if not claimed_effect else 'OK'
    }
    
    return diagnosis
```

### 可复现性验证

```
验证流程：
1. 重新执行原脚本（相同种子、相同数据）
2. 逐项对比输出（数值容差 ±0.1% 或浮点精度）
3. 生成差异报告
    ↓
┌─ 完全一致       → REPRODUCIBLE ✅
├─ 关键指标一致   → PARTIAL ⚠️（非关键输出差异）
└─ 关键指标不一致 → NOT REPRODUCIBLE ❌
```

⚠️ **铁律**：如果实验中修改了随机种子而声称"可复现"，标记为种子欺诈。

---

## 模式 4：plan — 实验设计对话

苏格拉底式实验设计。5 步对话：

1. **研究问题映射** → "你的研究问题是什么？哪些假设需要检验？"
2. **设计选择** → "随机对照试验还是观察性研究？样本量？"
3. **执行约束** → "哪些资源有限？时间、预算、设备？"
4. **分析方法预注册** → "分析计划预提交：检验方法、排除标准"
5. **终态条件** → "什么结果会改变你的结论？什么情况下实验是成功的？"

最终输出：实验设计文档 + 伦理清单 + 预注册分析计划。

---

## ARS Pipeline 集成

### 桥接方式

```
ARS Pipeline Stage 1 → 产出 RQ 简报 + 方法蓝图
    ↓
experiment-agent plan → 读取 RQ + 方法 → 设计实验
experiment-agent run/manage → 执行实验/管理研究
experiment-agent validate → 统计校验 + 可复现性
    ↓
产出的 Material Passport（含实验结果 + 验证状态）→ 喂入 ARS Pipeline Stage 2
```

### Material Passport 输出

```yaml
experiment_results:
  status: completed
  mode: run
  script: analysis.py
  exit_code: 0
  duration_sec: 45.2
  key_findings:
    - metric: "p-value"
      value: 0.032
      diagnosis: PASS
    - metric: "effect_size"
      value: 0.42
      diagnosis: PASS
  reproducibility:
    status: VERIFIED
    rerun_duration_sec: 44.8
    output_hash: "sha256:abc123"
  statistical_warnings: []
```

---

## 安全边界

| 规则 | 说明 |
|------|------|
| 不自动修改代码 | 只读取和执行，不修改用户脚本 |
| 不自动重试 | 崩溃后停止，报告状态 |
| 不接触原始参与者数据 | manage 模式只追踪元数据 |
| 统计描述不做结论 | "数据显示 X" ≠ "研究证明 X" |
| 不生成虚假结果 | 输出永远来自真实执行 |

---

## 环境

| 工具 | 版本 | 状态 |
|------|------|:--:|
| Python | 3.13.12 | ✅ |
| numpy | 2.4.6 | ✅ |
| scipy | 1.17.1 | ✅ |
| R | 4.5.3 | ✅ |
| Rscript | 4.5.3 | ✅ |

---

## 来源

本 Skill 基于 [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills) 的 `experiment-agent` Skill（v1.0）转化，原作者 Cheng-I Wu。遵循 CC-BY-NC 4.0 许可。
