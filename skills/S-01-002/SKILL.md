---
skill.schema: "yyc3-skill/v1"
skill.id: "S-01-002"
skill.name: "决策·跨 Agent 任务编排.Skill"
skill.domain: "决策统筹域"
skill.id_domain: "S-01"
owner.agent: "元启·天枢"
skill.version: "1.0.0"
skill.level: "L3"
skill.granularity: "场景 Skill"
skill.tags: ["任务编排", "多Agent协同", "五步法"]
skill.entry: "skills/S-01-002/SKILL.md"
updated_at: "2026-08-20"
---

# 决策·跨 Agent 任务编排.Skill

> 收编卡：物理实现为 managed 池 `antigravity-workflows`（多技能编排工作流），本卡定义标准契约与家族化编排规则。

## 衔接的现有实现

| 现有技能 | 职责分工 |
|---------|---------|
| `antigravity-workflows` | SaaS MVP 交付导向的多技能引导式编排（特定场景模板） |
| 本卡 | 泛化为规范 4.4 五步法编排契约，覆盖任意跨域场景 |

## 功能概述

跨 Agent 任务编排的场景级解决方案：按「目标→拆解→分派→汇总→决策」五步法统筹多个域的 Skill 协同，输出闭环交付物。元启·天枢专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 总目标 | 是 | string（自然语言） | ≤2KB |
| 2 | 参与域偏好 | 否 | list[S-XX] | 默认由拆解结果推断 |
| 3 | 约束条件 | 否 | JSON（时限/预算/禁区） | 无默认 |

来源要求：千行路由的移交包或家族成员直接发起；权限要求：发起方须有跨域编排权；质量基线：目标可拆解（不可拆解→先走 S-02-002 转译）。

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 编排权校验 + 约束条件红线扫描 | 无权→E-SEC-001 |
| 1 | 目标结构化 | 解析为可评估目标树 | 不可拆解→E-INP-001 退回转译 |
| 2 | 拆解 | 分解为子任务并标注归属域 | 跨域子任务须有契约 |
| 3 | 分派 | 按域派发至对应 Agent Skill（附 trace_id） | 目标不可用→E-SYS-001 降级建议 |
| 4 | 汇总 | 收集子结果，加权评估 | 部分失败→partial+失败清单 |
| 5 | 决策 | 生成最终方案，送 S-03 门禁 | 宗师门禁未过→退回修改 |

风格约束（天枢行）：≥3 备选编排路径供关键分叉；每步决策依据留痕；全程 trace_id 贯穿。

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "plan": [{ "subtask": "", "domain": "S-XX", "assignee": "", "contract": { "input": "", "output": "" } }],
    "results": [{ "subtask": "", "status": "", "summary": "", "trace_id": "" }],
    "final_decision": { "option": "", "rationale": "", "risks": [], "assumptions": [] }
  },
  "metadata": { "skill_id": "S-01-002", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 子任务部分失败 | E-SYS-001 | partial + 失败清单 + 已完成部分 | 子任务级退避 2 次 | 失败影响关键路径 |
| 编排全流程超时 | E-TMO-002 | 返回已完成阶段 + 续跑锚点 | 不重试（人工接续） | 超时 >30min |
| 汇总置信度不足 | E-CON-001 | 附告警 + 情景分支说明 | 不重试 | 用于重大决策 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 端到端交付合格率 | ≥90% | ≥10 场景完整走查（含 2 异常路径） |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：「为 Q4 产品上线做一次跨域准备度评估（质量+安全+运营）」
期望输出：plan[] 含 3 个域子任务与契约，results[] 附 trace_id，final_decision 附风险与假设。

## 边界与限制

- L3 编排件：子任务失败不阻断整体，输出 partial + 失败清单
- 禁止直接访问子任务 Agent 内部状态，只走契约
- 全流程超时返回续跑锚点，不静默丢失进度

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
