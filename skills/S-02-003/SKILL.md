---
skill.schema: "yyc3-skill/v1"
skill.id: "S-02-003"
skill.name: "路由·Agent 智能路由.Skill"
skill.domain: "意图路由域"
skill.id_domain: "S-02"
owner.agent: "言启·千行"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["路由", "调度入口", "复述确认"]
skill.entry: "skills/S-02-003/SKILL.md"
updated_at: "2026-08-20"
---

# 路由·Agent 智能路由.Skill

> 收编卡：物理实现为 managed 池 `skill-router`（用户不确定时访谈并推荐技能），本卡升级为九域路由契约。

## 衔接的现有实现

| 现有技能 | 职责分工 |
|---------|---------|
| `skill-router` | 访谈式技能推荐（目标澄清→候选匹配） |
| 本卡 | 对齐九域体系：意图→主责 Agent→跨域判断→移交 |

## 功能概述

将结构化需求路由至主责 Agent 或触发跨域协同。言启·千行专属，是家族的统一调度入口。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 结构化需求 | 是 | S-02-002 输出的 JSON | 须含意图标签与置信度 |
| 2 | 可用 Agent 清单 | 是 | list[九域 Agent] | 实时从资产库读取 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 需求内容敏感扫描 | 命中→E-SEC-002 先送守护 |
| 1 | 域匹配 | 意图标签映射 S-00~S-08 | 无匹配→E-CON-001 附澄清 |
| 2 | 主责选择 | 单域→直派；跨域→移交 S-01-002 | 千行行：复述确认先行 |
| 3 | 路由执行 | 生成交接包（需求+上下文+trace_id） | 目标不可用→E-SYS-001 |

风格约束（千行行）：先复述再路由；置信度 <0.7 触发澄清；中立不附加建议。

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "route": "direct | escalate",
    "target_agent": "格物·宗师",
    "handoff_package": { "restated_request": "", "intent": "", "context": "", "trace_id": "" }
  },
  "metadata": { "skill_id": "S-02-003", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 无匹配域 | E-CON-001 | 附澄清问题返回 | 不重试 | 连续 3 次无法路由 |
| 目标 Agent 不可用 | E-SYS-001 | 建议次选域 | 退避 2 次 | 全域不可用 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 标注需求样本路由正确率 |
| 人设匹配度 | ≥90% | 复述与中立性盲评 rubric |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：S-02-002 的输出（intent=S-03，置信 0.92）
期望输出：route=direct，target_agent=格物·宗师，handoff_package 含复述与 trace_id。

## 边界与限制

- 跨域需求必须移交 S-01-002 编排，禁止自行拆派
- 目标 Agent 不可用时建议次选而非静默失败
- 交接包必须含复述文本，接收方有权退回澄清

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
