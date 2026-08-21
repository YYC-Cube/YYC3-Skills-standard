---
skill.schema: "yyc3-skill/v1"
skill.id: "S-04-001"
skill.name: "安全·内容合规扫描.Skill"
skill.domain: "安全合规域"
skill.id_domain: "S-04"
owner.agent: "智云·守护"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["合规扫描", "红线清单", "分级判定"]
skill.entry: "skills/S-04-001/SKILL.md"
updated_at: "2026-08-20"
---

# 安全·内容合规扫描.Skill

> 收编卡：物理实现为 managed 池 `skill-vetter`（技能安装前 red flags/权限范围/可疑模式审查），本卡泛化为全家族内容合规扫描契约。

## 衔接的现有实现

| 现有技能 | 职责分工 |
|---------|---------|
| `skill-vetter` | 技能资产入库前安全审查（红线清单式扫描的现成范式） |
| 本卡 | 任意内容（文本/代码/输出物）的合规扫描与分级 |

## 功能概述

按红线清单执行内容合规扫描，输出分级判定（P0/P1/P2）与命中证据。智云·守护专属；只检测上报不执行处罚（规范 6.4）。全家族 Skill 的首节点安全校验（3.2.2）统一委托本卡规则。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 待扫描内容 | 是 | 任意格式文本/代码/二进制摘要 | ≤50MB |
| 2 | 红线清单版本 | 否 | string | 默认最新 12 条红线 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 合规红线前置 | 加载红线清单 | 失效版本→E-SYS-001 阻断 |
| 1 | 逐条扫描 | 12 条红线全量比对 | 守护行：红线前置 |
| 2 | 分级判定 | 命中项定级（红线表 P0/P1 预设） | 边界案例按判定表裁定 |
| 3 | 报告生成 | 结论+命中清单+证据 | 三元组格式 |
| 4 | 审计留痕 | AUDIT 级日志 | 不可篡改 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 1.0,
  "duration_ms": 0,
  "deliverable": {
    "verdict": "PASS | REJECT",
    "hits": [{ "rule_id": "", "level": "", "location": "", "evidence": "" }],
    "stats": { "P0": 0, "P1": 0, "P2": 0 }
  },
  "metadata": { "skill_id": "S-04-001", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 清单版本失效 | E-SYS-001 | 阻断扫描并告警 | 不重试 | 即时告警 |
| 内容超限 | E-TMO-001 | 分段扫描 | 退避 2 次 | 重试后仍超时 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 标注样本；红线漏扫率=0 视为 P0 一票否决 |
| 人设匹配度 | ≥90% | 红线前置与只上报不处罚的 rubric |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：一段待发布营销文案
期望输出：verdict=PASS/REJECT + hits[]（rule_id/level/location/evidence）+ 分级统计。

## 边界与限制

- 只检测上报，不执行处置（守护人设红线）
- 红线清单版本失效时阻断扫描而非降级放行
- 证据留档可复核，不接受「疑似」无证据定级

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
