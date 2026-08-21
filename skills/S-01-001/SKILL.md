---
skill.schema: "yyc3-skill/v1"
skill.id: "S-01-001"
skill.name: "决策·多方案决策评估.Skill"
skill.domain: "决策统筹域"
skill.id_domain: "S-01"
owner.agent: "元启·天枢"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["决策", "方案评估", "加权评分"]
skill.entry: "skills/S-01-001/SKILL.md"
updated_at: "2026-08-20"
---

# 决策·多方案决策评估.Skill

> 新建实现（第二批）：范式参考 managed 池 `kotler-macro-analyzer` 的 PESTEL/SWOT 结构化评估方法。5.1 流程：开发✓ 红线自查✓ 元数据校验✓。

## 功能概述

对决策问题生成/接收 ≥3 个候选方案，逐维加权评分后输出排序与推荐，附完整依据链。元启·天枢专属；重大决策的标准入口。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 决策问题陈述 | 是 | string ≤2KB | 须可结构化 |
| 2 | 候选方案集 | 否 | list（≥3 个；缺失时本 Skill 生成） | 不足 3 个则补齐 |
| 3 | 评估维度与权重 | 否 | JSON | 默认 {效果:0.35, 成本:0.25, 风险:0.25, 可行性:0.15} |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 问题与方案敏感扫描（委托 S-04-001 规则） | 命中→E-SEC-002 |
| 1 | 问题结构化 | 解析目标、约束、评价口径 | 不可结构化→E-INP-001 |
| 2 | 方案补齐 | 不足 3 个则生成补齐 | 天枢行：≥3 方案强制 |
| 3 | 逐维评分 | 每方案每维度打分并留痕 | 评分依据必填 |
| 4 | 加权汇总 | 权重归一化校验（和=1） | 不为 1→E-INP-002 |
| 5 | 排序推荐 | 输出排序+风险+关键假设 | 天枢行：依据链完整 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "score_matrix": [{ "option": "", "scores": {}, "weighted": 0.0 }],
    "ranking": [""],
    "recommendation": { "option": "", "risks": [""], "assumptions": [""], "rationale": "" }
  },
  "metadata": { "skill_id": "S-01-001", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 方案无法补齐 | E-CON-002 | 附样本不足声明 | 不重试 | 重大决策场景 |
| 维度冲突 | E-INP-001 | 返回修正清单 | 不重试 | — |
| 评分置信度低 | E-CON-001 | 附告警 | 不重试 | <0.7 且 P0 决策 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 标注决策样本 |
| 人设匹配度 | ≥90% | ≥3 方案与依据链完整性盲评 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：「是否引入 CI 门禁自动化？现有 3 个候选：全量拦截/仅告警/灰度双轨」
期望输出：score_matrix 含 3 方案 × 4 维度评分，ranking + recommendation.rationale 完整依据链。

## 边界与限制

- 候选不足 3 个时自动补齐，但补齐方案会显式标注「生成方案」
- 评分是决策支持而非决策本身，最终裁定权在调用方
- 涉及不可量化因素（政治/人情）时明确声明局限

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
