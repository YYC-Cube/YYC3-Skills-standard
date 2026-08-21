---
skill.schema: "yyc3-skill/v1"
skill.id: "S-05-004"
skill.name: "匹配·匹配质量评估.Skill"
skill.domain: "推荐匹配域"
skill.id_domain: "S-05"
owner.agent: "千里·伯乐"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["质量评估", "评估指标", "理由链", "画像", "指标"]
skill.entry: "skills/S-05-004/SKILL.md"
updated_at: "2026-08-21"
---

# 匹配·匹配质量评估.Skill

> 收编卡：物理实现复用 managed 池「评估指标」范式（匹配结果→指标计算→质量评分），泛化到 Agent 匹配质量评估域。
> 千里·伯乐专属。

## 衔接的现有实现

| 现有技能 | 职责分工 |
| --------- | --------- |
| 评估指标范式（managed 池） | 提供「匹配结果→指标计算→质量评分」评估框架 |
| 本卡 | Agent 匹配质量评估契约 |

## 功能概述

对匹配推荐结果执行质量评估，计算准确率、召回率、覆盖率、多样性、画像契合度等多维指标，输出质量评分与改进理由链。评估遵循客观原则，不迎合不修饰。千里·伯乐专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
| --- | ------ | ------ | ---------- | ----------- |
| 1 | 匹配结果集 | 是 | JSON（推荐项+得分+理由链） | ≥1 项 |
| 2 | 标注真值集 | 是 | JSON（正确匹配+负样本） | ≥1 项 |
| 3 | 评估维度 | 否 | JSON | 默认 5 维（准确/召回/覆盖/多样/契合） |
| 4 | 评估方法 | 否 | enum: holdout/cross/full | 默认 holdout |
| 5 | 画像上下文 | 否 | JSON | 用于画像契合度计算 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
| ------ | ------ | ------ | -------- |
| 0 | 🔒安全校验 | 标注真值合法性 + 匹配结果完整性 | 不完整→E-INP-001 |
| 1 | 指标计算 | 逐维度计算评估指标 | 计算依据留痕 |
| 2 | 质量评分 | 加权聚合生成综合评分 | 权重理由链三段式 |
| 3 | 画像契合度 | 与画像上下文对齐分析 | 契合度低于阈值→告警 |
| 4 | 改进建议 | 生成优化方向与改进理由链 | 伯乐行三段式强制 |
| 5 | 客观校验 | 不迎合不修饰客观结论 | 主观偏差→E-OUT-002 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "quality_score": 0.0,
    "metrics": {
      "accuracy": 0.0,
      "recall": 0.0,
      "coverage": 0.0,
      "diversity": 0.0,
      "profile_fit": 0.0
    },
    "metric_weights": [],
    "reasoning_chain": "",
    "improvement_suggestions": [],
    "evaluation_method": "holdout"
  },
  "metadata": {
    "skill_id": "S-05-004",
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
| 标注真值缺失 | E-INP-001 | 拒绝并附精简清单 | 不重试 | — |
| 指标计算失败 | E-CAL-001 | 降级为部分指标 | 退避 2 次 | 核心指标失败 |
| 画像契合度低 | E-FTT-001 | 告警并保留结果 | 不重试 | 契合度 <60% |
| 评估超时 | E-TMO-001 | 返回已有部分指标 | 退避 2 次 | 重试后仍超时 |
| 样本不足 | E-SMP-001 | 降级为粗粒度评估 | 不重试 | 样本 <10 项 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
| ------ | ------ | --------- |
| 评估准确率 | ≥95% | 与人工评估对齐 |
| 指标计算完整度 | 100% | 5 维指标全量计算 |
| 评估延迟 P95 | ≤300ms | 性能基准测试 |
| 客观性评分 | ≥90% | 主观偏差检测 |
| 改进建议采纳率 | ≥80% | 改进建议效果跟踪 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：匹配结果=[{"id":"cand-001","score":0.92,"reason":"..."}] + 标注=[{"correct":["cand-001"],"negative":["cand-002"]}] + 方法="holdout"
期望输出：quality_score=0.88 + metrics.accuracy=0.95 + improvement_suggestions=[...] + reasoning_chain 三段式。

**输入**：匹配结果=[{"id":"cand-001","score":0.45}] + 标注=[] + 方法="holdout"
期望输出：status="error" + 错误码 E-INP-001 + 精简清单。

## 边界与限制

- 评估遵循客观原则，不迎合不修饰
- 画像契合度计算依赖外部画像输入
- 评估结果用于改进匹配，不用于考核
- 评估指标版本需走规范 5.1 流程更新
- 不处理评估结果存储（存储由外部系统），本卡只做评估

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：千里·伯乐（推荐匹配域 Owner）
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 评估指标维度变更时需同步更新本卡的指标引用
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-21）
