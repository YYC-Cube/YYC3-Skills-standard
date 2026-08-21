---
skill.schema: "yyc3-skill/v1"
skill.id: "S-06-004"
skill.name: "分析·故障根因分析.Skill"
skill.domain: "经营分析域"
skill.id_domain: "S-06"
owner.agent: "语枢·万物"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["根因分析", "故障诊断", "5Why", "鱼骨图", "结论", "来源"]
skill.entry: "skills/S-06-004/SKILL.md"
updated_at: "2026-08-21"
---

# 分析·故障根因分析.Skill

> 收编卡：物理实现复用 managed 池「根因分析」范式（故障现象→因果链→根因定位），泛化到 Agent 故障根因分析域。
> 语枢·万物专属。

## 衔接的现有实现

| 现有技能 | 职责分工 |
| --------- | --------- |
| 根因分析范式（managed 池） | 提供「故障现象→因果链→根因定位」分析框架 |
| 本卡 | Agent 故障根因分析契约 |

## 功能概述

对系统/业务故障执行根因分析，运用 5Why 追问与鱼骨图分解，构建故障现象到根因的因果链，输出根因结论与证据来源。结论先行，来源必注。语枢·万物专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
| --- | ------ | ------ | ---------- | ----------- |
| 1 | 故障现象 | 是 | JSON（现象描述+影响范围+发生时间） | 非空 |
| 2 | 上下文数据 | 是 | JSON（日志/指标/配置/变更） | ≥2 类 |
| 3 | 分析方法 | 否 | enum: 5why/fishbone/both | 默认 both |
| 4 | 分析深度 | 否 | enum: shallow/standard/deep | 默认 standard |
| 5 | 时间窗口 | 否 | JSON | 故障前后各 30 分钟 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
| ------ | ------ | ------ | -------- |
| 0 | 🔒安全校验 | 上下文数据完整性 + 时间一致性 | 缺数据→E-INP-001 |
| 1 | 故障现象解析 | 结构化现象+影响+时间 | 字段缺失→标注 |
| 2 | 5Why 追问 | 逐层追问因果链 | 追问依据留痕 |
| 3 | 鱼骨图分解 | 按 6M 维度分解可能原因 | 分解来源可溯 |
| 4 | 根因定位 | 综合定位最可能根因 | 根因结论先行 |
| 5 | 证据链生成 | 输出根因+证据+来源 | 万物行：结论+来源 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "root_cause": {
      "category": "",
      "description": "",
      "confidence": 0.0
    },
    "causal_chain": [
      {"why": "", "answer": "", "evidence": ""}
    ],
    "fishbone": {
      "man": [],
      "machine": [],
      "material": [],
      "method": [],
      "measurement": [],
      "environment": []
    },
    "evidence_sources": [],
    "conclusion": ""
  },
  "metadata": {
    "skill_id": "S-06-004",
    "skill_version": "1.0.0",
    "trace_id": "",
    "sources": []
  }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
| --------- | -------- | --------- | --------- | ---------------- |
| 上下文数据缺失 | E-INP-001 | 拒绝并附精简清单 | 不重试 | — |
| 5Why 追问失败 | E-5WY-001 | 降级为鱼骨图分析 | 不重试 | — |
| 鱼骨图分解失败 | E-FSH-001 | 降级为定性分析 | 不重试 | — |
| 根因置信度低 | E-CFD-001 | 标注并列出候选根因 | 不重试 | 置信度 <60% |
| 分析超时 | E-TMO-001 | 返回已有部分分析 | 退避 2 次 | 重试后仍超时 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
| ------ | ------ | --------- |
| 根因定位准确率 | ≥90% | 与人工复盘对齐 |
| 因果链完整度 | ≥95% | 5Why 层级完整 |
| 证据可溯率 | 100% | 证据来源全量标注 |
| 分析延迟 P95 | ≤600ms | 性能基准测试 |
| 结论可解释性 | ≥85% | 专家评审可解释性 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：现象={"desc":"服务超时","impact":"P1","time":"..."} + 上下文={"logs":[...],"metrics":[...]} + 方法="both" + 深度="standard"
期望输出：root_cause + causal_chain 5 层 + fishbone 6M 完整 + evidence_sources + conclusion 三段式。

**输入**：现象={"desc":"服务超时"} + 上下文={}
期望输出：status="error" + 错误码 E-INP-001 + 精简清单。

## 边界与限制

- 结论先行，来源必注
- 仅做根因分析，不负责修复（修复归 S-06-005）
- 根因置信度低于阈值时必须标注并列候选
- 分析版本需走规范 5.1 流程更新
- 不处理故障数据存储（存储由外部系统），本卡只做分析

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：语枢·万物（经营分析域 Owner）
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 分析方法变更时需同步更新本卡的方法引用
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-21）
