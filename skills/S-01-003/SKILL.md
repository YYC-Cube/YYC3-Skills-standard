---
skill.schema: "yyc3-skill/v1"
skill.id: "S-01-003"
skill.name: "决策·冲突仲裁.Skill"
skill.domain: "决策统筹域"
skill.id_domain: "S-01"
owner.agent: "元启·天枢"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["冲突仲裁", "裁定", "依据留痕"]
skill.entry: "skills/S-01-003/SKILL.md"
updated_at: "2026-08-20"
---

# 决策·冲突仲裁.Skill

> 收编卡：物理实现为 managed 池 `osterwalder-canvas-architect`（九块商业模式画布的逻辑一致性校验与迭代咨询），本卡泛化为通用冲突仲裁契约。

## 衔接的现有实现

| 现有技能 | 职责分工 |
|---------|---------|
| `osterwalder-canvas-architect` | 画布块间逻辑冲突检测与迭代修正（冲突仲裁在商业模式域的实例） |
| 本卡 | 泛化为任意双/多方立场的结构化仲裁 |

## 功能概述

对结构化冲突（域重叠裁定、方案分歧、资源争用、逻辑不一致）执行规则匹配仲裁，输出带完整依据链的裁定结论。元启·天枢专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 冲突描述与各方立场 | 是 | JSON 或结构化 markdown | 各方立场须可结构化 |
| 2 | 仲裁规则集 | 否 | 规则集编号 | 默认家族规范最新版 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 仲裁请求来源与规则集版本校验 | 失效版本→E-SYS-001 |
| 1 | 立场结构化 | 各方立场转为可比对结构 | 无法结构化→E-INP-002 |
| 2 | 规则匹配 | 逐条规则比对命中 | 规则未覆盖→E-CON-001 |
| 3 | 裁定生成 | 输出结论 + 规则引用 + 依据链 | 天枢行：依据链完整 |
| 4 | 留痕 | 台账登记 | append-only |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "verdict": "支持方A / 支持方B / 折中方案 / 无法裁定",
    "rule_refs": ["规则编号与条文"],
    "rationale": "完整依据链",
    "ledger_ref": "台账登记号"
  },
  "metadata": { "skill_id": "S-01-003", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 规则未覆盖 | E-CON-001 | 输出「无法裁定」+人工升级建议 | 不重试 | 涉及 P0 级资源 |
| 立场不可结构化 | E-INP-002 | 退回 S-02-002 转译 | 不重试 | — |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 标注冲突样本 |
| 人设匹配度 | ≥90% | 依据链完整性盲评 rubric |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：「S-00 与 S-04 都声称拥有『敏感内容扫描』能力，归属争议」
期望输出：verdict + rule_refs 引用规范 2.2 域边界条款 + 完整 rationale。

## 边界与限制

- 规则未覆盖时输出「无法裁定」而非强行裁定
- 只出裁定结论与依据，不执行处罚（处置归天枢）
- 台账 append-only，裁定记录不可删改

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
