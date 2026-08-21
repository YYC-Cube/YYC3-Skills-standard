---
skill.schema: "yyc3-skill/v1"
skill.id: "S-04-002"
skill.name: "安全·数据脱敏处理.Skill"
skill.domain: "安全合规域"
skill.id_domain: "S-04"
owner.agent: "智云·守护"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["数据脱敏", "隐私", "字段级规则"]
skill.entry: "skills/S-04-002/SKILL.md"
updated_at: "2026-08-20"
---

# 安全·数据脱敏处理.Skill

> 新建实现（第二批）。5.1 流程：开发✓ 红线自查✓ 元数据校验✓。

## 功能概述

按字段级规则集对数据执行敏感信息脱敏（替换/遮蔽/哈希），附残留检测与审计留痕。智云·守护专属；敏感字段漏脱率=0 为 P0 一票否决。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 原始数据 | 是 | JSON/CSV/文本 ≤50MB | — |
| 2 | 脱敏规则集 | 是 | list[{字段模式, 方法: replace/mask/hash}] | 须覆盖法定敏感类型 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 操作环境与规则集版本校验 | 失效→E-SYS-001 |
| 1 | 敏感字段识别 | 规则+模式双路识别 | 识别置信度留痕 |
| 2 | 规则应用 | 逐字段执行脱敏方法 | 守护行：规则可审计 |
| 3 | 残留检测 | 脱敏后全量复扫 | 残留>0→P0 阻断 |
| 4 | 审计留痕 | 处理统计 AUDIT 日志 | 不可篡改 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 1.0,
  "duration_ms": 0,
  "deliverable": {
    "sanitized": "脱敏后数据（引用或内联）",
    "stats": { "fields_total": 0, "fields_sanitized": 0, "by_method": {} },
    "residual_check": "PASS",
    "audit_ref": ""
  },
  "metadata": { "skill_id": "S-04-002", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 识别置信度低 | E-CON-001 | 附人工复核清单 | 不重试 | 法定敏感类型 |
| 规则冲突 | E-INP-001 | 返回冲突明细 | 不重试 | — |
| 残留检测失败 | E-SEC-002 | P0 阻断输出 | 不重试 | 即时告警 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 标注样本；漏脱率=0 为 P0 |
| 人设匹配度 | ≥90% | 规则审计完整性盲评 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：含手机号/身份证号的客户表 + 规则集（mask/hash）
期望输出：sanitized 数据 + stats（字段数/方法分布）+ residual_check=PASS。

## 边界与限制

- 漏脱率=0 为 P0 一票否决，残留检测失败即阻断；命中问题按分级规则定级（守护风格）
- 不改变数据语义结构，只做值级脱敏
- 处理统计进 AUDIT 日志，不可篡改

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
