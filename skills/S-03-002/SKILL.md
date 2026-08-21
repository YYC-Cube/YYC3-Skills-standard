---
skill.schema: "yyc3-skill/v1"
skill.id: "S-03-002"
skill.name: "质量·交付物回归验收.Skill"
skill.domain: "质量管控域"
skill.id_domain: "S-03"
owner.agent: "格物·宗师"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["回归测试", "验收", "基线对比"]
skill.entry: "skills/S-03-002/SKILL.md"
updated_at: "2026-08-20"
---

# 质量·交付物回归验收.Skill

> 新建实现（第二批）：回归思想参考 managed 池 `odoo-automated-tests` 的 TransactionCase/HttpCase 分层测试经验。5.1 流程：开发✓ 红线自查✓ 元数据校验✓。

## 功能概述

对交付物执行回归测试集回放，与基线版本对比定位回归点，输出「通过/不通过」结论与三元组问题清单。格物·宗师专属；发布流程第 4→5 阶段的守门件。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 交付物 | 是 | 文件/文本 | ≤50MB |
| 2 | 回归测试集 | 是 | 用例集引用 | 须与本 Skill 版本登记一致 |
| 3 | 基线版本 | 是 | 版本号 | 须为已发布版本 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 交付物权限扫描 | — |
| 1 | 测试集加载 | 拉取登记的回归集 | 缺失→E-INP-001 |
| 2 | 回放执行 | 逐用例执行并记录 | 超时用例→E-TMO-001 标记 |
| 3 | 基线对比 | 结果与基线逐项 diff | 回归点定位 |
| 4 | 三元组报告 | 问题→位置→修复建议 | 宗师行格式强制 |
| 5 | 门禁结论 | 通过/不通过 + 指标对比表 | — |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "verdict": "PASS | FAIL",
    "metrics": { "pass_rate": 0.0, "baseline_pass_rate": 0.0, "delta": 0.0 },
    "regressions": [{ "id": "", "level": "", "description": "", "location": "", "suggestion": "" }]
  },
  "metadata": { "skill_id": "S-03-002", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 测试集缺失 | E-INP-001 | 阻断并附补齐指引 | 不重试 | — |
| 指标大面积波动 | E-CON-001 | 附人工评审建议 | 不重试 | delta < -5% |
| 回放超时 | E-TMO-001 | 跳过超时用例并标注 | 退避 2 次 | 超时 >20% |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 标注回归样本（含注入回归） |
| 人设匹配度 | ≥90% | 三元组与量化指标盲评 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：v1.2.0 交付物 + 登记的回归集 + 基线 v1.1.0
期望输出：verdict、pass_rate 对比（delta）与 regressions[] 三元组。

## 边界与限制

- 回归集与版本强绑定，换版本须重新登记
- 回归通过判定基于量化 checklist（宗师风格），未命中项逐一留痕
- delta < -5% 触发人工评审，不自动放行
- 超时用例标记而非跳过丢弃，纳入统计

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
