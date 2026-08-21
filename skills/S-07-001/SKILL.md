---
skill.schema: "yyc3-skill/v1"
skill.id: "S-07-001"
skill.name: "预测·业务趋势预测.Skill"
skill.domain: "预测预警域"
skill.id_domain: "S-07"
owner.agent: "预见·先知"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["趋势预测", "置信区间", "情景分析"]
skill.entry: "skills/S-07-001/SKILL.md"
updated_at: "2026-08-20"
---

# 预测·业务趋势预测.Skill

> 新建实现：S-07 域当前为空白域，本 Skill 为域内首个完整实现；可复用 managed 池 `a-stock-analysis` 的行情序列数据作为输入源之一。

## 功能概述

对业务指标序列（行情/营收/流量/容量等）执行趋势预测：基线假设先行、置信区间、三情景输出。预见·先知专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 历史序列数据 | 是 | 时序 JSON/CSV（≥12 期） | <12 期→E-CON-002 |
| 2 | 预测窗口 | 是 | int（期数） | 1~24 期 |
| 3 | 外部变量 | 否 | list[变量名] | 无默认 |
| 4 | 数据源 | 否 | managed 技能标识 | 如 a-stock-analysis |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 数据权限与敏感性扫描 | — |
| 1 | 基线声明 | 显式列出基线、假设、预测窗口 | 先知行：基线先行强制 |
| 2 | 数据质检 | 断点/异常值/季节性检测 | 断点→E-INP-002 |
| 3 | 拟合与区间 | 模型拟合 + 置信区间计算 | 区间覆盖率自检 |
| 4 | 情景分析 | 乐观/基准/悲观三情景 | 不给假精确 |
| 5 | 输出 | 附假设清单与局限声明 | — |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "baseline": { "assumptions": [""], "window": "", "data_span": "" },
    "forecast": { "point": [0], "ci_lower": [0], "ci_upper": [0] },
    "scenarios": { "optimistic": "", "base": "", "pessimistic": "" },
    "limitations": [""]
  },
  "metadata": { "skill_id": "S-07-001", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

置信度=历史回测区间覆盖率（如 0.85 表示回测期 85% 落入区间）。

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 样本不足 | E-CON-002 | 明确声明不可信并拒绝点估计 | 不重试 | — |
| 数据断点 | E-INP-002 | 附断点清单要求补数 | 不重试 | 断点>20% |
| 回测失效 | E-CON-001 | 附失效说明+人工复核建议 | 不重试 | 用于重大决策 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 样本回测（方向准确率+区间覆盖） |
| 人设匹配度 | ≥90% | 基线先行+情景分析 rubric |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：12 期月营收序列 + 预测窗口 6 期
期望输出：baseline（假设清单）+ forecast（点估+区间）+ 三情景 + limitations。

## 边界与限制

- 样本 <12 期拒绝点估计（E-CON-002），只给定性说明
- 先声明基线假设再给结论（先知人设红线）
- 给情景分析，不给假精确

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
