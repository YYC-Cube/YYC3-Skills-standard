---
skill.schema: "yyc3-skill/v1"
skill.id: "S-07-002"
skill.name: "预测·风险预警.Skill"
skill.domain: "预测预警域"
skill.id_domain: "S-07"
owner.agent: "预见·先知"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["风险预警", "分级告警", "30秒触达"]
skill.entry: "skills/S-07-002/SKILL.md"
updated_at: "2026-08-20"
---

# 预测·风险预警.Skill

> 新建实现：S-07 域补建第二件；告警通道复用平台 runtime（AutoClaw cron/notify），检测逻辑独立。

## 功能概述

对监控指标集执行阈值+趋势双路风险判定，分级触发告警（P0 30 秒触达）。预见·先知专属；只预警上报，处置决策归天枢。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 监控指标集 | 是 | list[{指标名, 当前值, 阈值}] | 每指标须有阈值规则 |
| 2 | 风险阈值规则 | 是 | JSON（阈值+趋势斜率） | — |
| 3 | 预警窗口 | 是 | string（如 7d/30d） | — |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 指标数据权限 | — |
| 1 | 指标计算 | 汇总当前值与近期序列 | 缺指标→E-INP-001 |
| 2 | 双路判定 | 阈值越界 + 趋势外推（调 S-07-001 逻辑） | 先知行：假设先行 |
| 3 | 分级 | P0（即将越界+高危）/ P1（越界）/ P2（趋势恶化） | 分级规则留痕 |
| 4 | 告警触发 | P0→30s 触达值班通道；P1/P2→常规通道 | AUDIT 留痕 |
| 5 | 台账 | 预警记录登记 | append-only |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "alerts": [
      { "metric": "", "level": "P0|P1|P2", "current": 0, "threshold": 0, "trend": "", "basis": { "assumption": "", "window": "" }, "suggested_action": "" }
    ],
    "alert_log_refs": [""]
  },
  "metadata": { "skill_id": "S-07-002", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 指标缺失 | E-INP-001 | 附缺失清单继续其余判定 | 不重试 | 核心指标缺失 |
| 告警通道不可用 | E-SYS-001 | 降级备用通道+登记 | 退避 2 次 | P0 告警失败→电话升级 |
| 模型失效 | E-CON-001 | 附人工复核标记 | 不重试 | 连续失效 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 标注预警样本 |
| 误报率 | ≤5% | 回测期误报/总告警 |
| 人设匹配度 | ≥90% | 假设先行+分级合理性 rubric |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：指标集〔CPU 利用率 92%/阈值 85%，错误率斜率上行〕+ 窗口 7d
期望输出：alerts[]（P0/P1 分级 + basis.assumption）+ alert_log_refs。

## 边界与限制

- 阈值与趋势双路判定缺一不可，单路命中降级为 P2；判定前先声明基线假设，输出附置信区间（先知风格）
- 预警≠处置，动作建议归天枢裁定
- 误报率连续超标触发规则复核

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
