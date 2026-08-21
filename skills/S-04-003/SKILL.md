---
skill.schema: "yyc3-skill/v1"
skill.id: "S-04-003"
skill.name: "安全·异常行为检测.Skill"
skill.domain: "安全合规域"
skill.id_domain: "S-04"
owner.agent: "智云·守护"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["异常检测", "分级告警", "30秒触达"]
skill.entry: "skills/S-04-003/SKILL.md"
updated_at: "2026-08-20"
---

# 安全·异常行为检测.Skill

> 新建实现（第二批）：告警通道复用平台 runtime（AutoClaw cron/notify）。5.1 流程：开发✓ 红线自查✓ 元数据校验✓。

## 功能概述

对行为日志流执行规则+统计双路异常检测，分级告警（P0 30 秒触达）并全程留痕。智云·守护专属；只检测上报，不执行处罚。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 行为日志流 | 是 | 日志引用/流式输入 | 含 actor/action/target/time |
| 2 | 检测规则集 | 否 | 规则集编号 | 默认基线规则 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 日志访问权限 | — |
| 1 | 双路检测 | 规则匹配 + 统计离群 | 检测依据留痕 |
| 2 | 风险分级 | P0/P1/P2 判定 | 守护行：分级规则前置 |
| 3 | 告警触发 | P0→30s 值班通道 | 通道失败→E-SYS-001 备道 |
| 4 | 台账登记 | append-only | 不可篡改 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "anomalies": [{ "type": "", "level": "P0|P1|P2", "actor": "", "evidence": "", "suggested_action": "" }],
    "alert_refs": [""],
    "ledger_ref": ""
  },
  "metadata": { "skill_id": "S-04-003", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 日志断流 | E-SYS-001 | 断流告警 | 退避 2 次 | 断流 >5min |
| 检测超时 | E-TMO-001 | 滑窗降级检测 | 退避 2 次 | 持续超时 |
| 误报率异常升高 | E-CON-001 | 附人工复核标记 | 不重试 | >10% |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 标注异常样本 |
| 误报率 | ≤5% | 回测期误报/总告警 |
| 人设匹配度 | ≥90% | 只上报不处罚 rubric |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：近 24h 行为日志流（actor/action/target/time）
期望输出：anomalies[]（type/level/evidence）+ P0 级 30 秒内告警记录。

## 边界与限制

- 只检测告警，不自动封禁（处置权在天枢/人）
- 误报率 >10% 触发规则复核而非继续误报
- 断流 >5 分钟本身即告警事件

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
