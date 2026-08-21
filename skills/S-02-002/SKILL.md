---
skill.schema: "yyc3-skill/v1"
skill.id: "S-02-002"
skill.name: "路由·需求结构化转译.Skill"
skill.domain: "意图路由域"
skill.id_domain: "S-02"
owner.agent: "言启·千行"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "原子 Skill"
skill.tags: ["需求转译", "结构化", "schema"]
skill.entry: "skills/S-02-002/SKILL.md"
updated_at: "2026-08-20"
---

# 路由·需求结构化转译.Skill

> 新建实现（第二批）。5.1 流程：开发✓ 红线自查✓ 元数据校验✓。

## 功能概述

将自然语言需求转译为目标 JSON Schema 的结构化对象，附缺失字段清单与澄清问题。言启·千行专属；S-02-003 路由的前置件。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 自然语言需求 | 是 | string ≤8KB | 非空 |
| 2 | 目标 schema | 是 | JSON Schema 引用或内联 | 须为合法 schema |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 需求内容敏感扫描 | — |
| 1 | 复述确认 | 转译前复述需求要点 | 千行行：复述先行 |
| 2 | schema 校验 | 目标 schema 合法性 | 非法→E-INP-002 |
| 3 | 字段映射 | 需求要素映射 schema 字段 | 无法映射→E-CON-001 附澄清 |
| 4 | 缺失清单 | 必填缺失字段生成澄清问题 | 中立不补造 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "structured": { "符合目标 schema 的对象": "" },
    "missing_fields": [""],
    "clarifications": [""],
    "restatement": ""
  },
  "metadata": { "skill_id": "S-02-002", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| schema 非法 | E-INP-002 | 返回 schema 错误详情 | 不重试 | — |
| 字段无法映射 | E-CON-001 | 附澄清问题 | 不重试 | 连续 3 次 |
| 转译置信度低 | E-CON-001 | 附告警+澄清 | 不重试 | — |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 样本字段级比对 |
| 人设匹配度 | ≥90% | 复述准确+不补造盲评 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：「我们要给新客户做个方案」+ 目标 schema（含 client/budget/scope/deadline 字段）
期望输出：structured 对象 + missing_fields=[budget, deadline] + clarifications。

## 边界与限制

- 缺失字段只列清单，禁止编造补全（中立转译红线）
- schema 非法时拒收并返回错误详情，不猜测意图
- 敏感字段（身份证/密钥类）命中即移交 S-04

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
