---
skill.schema: "yyc3-skill/v1"
skill.id: "S-00-001"
skill.name: "基础·文档解析转换.Skill"
skill.domain: "通用基础域"
skill.id_domain: "S-00"
owner.agent: "全族共享"
skill.version: "1.0.0"
skill.level: "L1"
skill.granularity: "原子 Skill"
skill.tags: ["文档解析", "格式转换", "PDF"]
skill.entry: "skills/S-00-001/SKILL.md"
updated_at: "2026-08-20"
---

# 基础·文档解析转换.Skill

> 收编卡：本 Skill 按《YYC³ Skills 标准设计规范》v1.0.0 将现有 managed 技能收编为标准资产。
> 物理实现：managed 池原位（不入本库重写），本卡是标准定义与调用契约。

## 衔接的现有实现

| 现有技能 | 职责分工 |
|---------|---------|
| `pdf` / `pdf-text-extractor` / `autoclaw-pdf-ocr` | PDF 解析与文本抽取（含 OCR） |
| `pdf-creator` | PDF 生成 |
| `wps` | Word/Excel/PPT 创建编辑转换 |

调用方式：按 managed 池各技能的 SKILL.md 触发条件调用，本卡不改变其行为，只统一契约。

## 功能概述

文档解析与格式转换的原子能力：输入任意支持格式的文档，输出结构化文本或目标格式文档。全族共享，零业务逻辑（规范 6.0）。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 源文档 | 是 | md/txt/docx/pdf/xlsx/pptx 文件路径 | ≤100MB；须在调用方权限域内 |
| 2 | 目标格式 | 否 | 枚举：md/json/txt/pdf/docx | 默认 md |

来源要求：调用方 Agent 或用户提供；权限要求：文件须可读且未命中 S-04 红线；质量基线：文件未损坏可解析。

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 文件来源权限 + 病毒/敏感扫描（委托 S-04-001 规则） | 不通过→E-SEC-*，终止 |
| 1 | 格式探测 | 按魔数识别实际格式 | 未知格式→E-INP-002 |
| 2 | 解析 | 调用对应 managed 技能（pdf 三件套 / wps） | 解析失败→E-INP-002 |
| 3 | 渲染 | 转目标格式输出 | 转换不可行→E-INP-002 附支持清单 |

风格约束：无（S-00 零业务逻辑）。

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.99,
  "duration_ms": 0,
  "deliverable": {
    "output_path": "转换结果文件路径",
    "source_format": "pdf",
    "target_format": "md",
    "page_count": 0
  },
  "metadata": { "skill_id": "S-00-001", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

状态判定：目标文档生成且可再解析=success；部分页转换=partial；无法转换=failed。置信度=成功解析页数/总页数。

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 格式不支持 | E-INP-002 | 返回支持格式清单 | 不重试 | 连续 3 次同类请求 |
| 大文件超时 | E-TMO-001 | 分段解析返回部分结果 | 指数退避 2 次 | 重试后仍超时 |
| 解析置信度低 | E-CON-001 | 附 OCR 置信度告警 | 不重试 | 置信度<0.8 且法律/合规用途 |

<!-- SECTION:evaluation-metrics -->
## 评测指标（规范 4.5）

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 自动化测试通过率 | ≥99% | 200 用例回放（含 20 边界：加密件/损坏件/空文件） |

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任：全族共享（天枢代管准入，宗师代管质量）
- 底层 managed 技能更新时本卡契约不变；契约变更须升主版本并走 5.1 流程

<!-- SECTION:usage-examples -->
## 使用示例

```json
{ "source": "/path/report.pdf", "target_format": "md" }
```
期望输出：status=success，deliverable.output_path 指向生成的 md，page_count 与源一致。

## 边界与限制

- 仅做确定性转换，不做内容改写或摘要（需摘要请用 S-06/S-08 技能）
- 扫描件依赖 OCR，置信度低于 0.8 时附告警而非静默输出
- 加密/受保护文档直接拒收（E-INP-002），不做破解
