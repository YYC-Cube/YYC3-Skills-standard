---
skill.schema: "yyc3-skill/v1"
skill.id: "S-02-001"
skill.name: "路由·意图识别与分类.Skill"
skill.domain: "意图路由域"
skill.id_domain: "S-02"
owner.agent: "言启·千行"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "原子 Skill"
skill.tags: ["意图识别", "分类", "置信度"]
skill.entry: "skills/S-02-001/SKILL.md"
updated_at: "2026-08-20"
---

# 路由·意图识别与分类.Skill

> 新建实现（第二批）：交互外壳参考 managed 池 `skill-router` 的访谈式澄清。5.1 流程：开发✓ 红线自查✓ 元数据校验✓。

## 功能概述

对自然语言请求执行意图分类（映射 S-00~S-08 九域 + 通用/闲聊）并输出置信度。言启·千行专属；家族统一入口的第一环。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 自然语言请求 | 是 | string ≤8KB | 非空 |
| 2 | 候选意图集 | 否 | list | 默认九域 + 通用/闲聊 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 请求内容敏感扫描 | 命中→E-SEC-002 先送守护 |
| 1 | 复述确认 | 低置信先复述请求要点 | 千行行：复述先行强制 |
| 2 | 意图分类 | 映射候选意图标签 | 无匹配→E-CON-001 |
| 3 | 置信度评估 | 输出 0~1 置信度 | <0.7 触发澄清问题 |
| 4 | 歧义检测 | 多意图命中时生成澄清清单 | 中立不臆断 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "intent": "S-XX 或 general|chitchat",
    "confidence": 0.0,
    "restatement": "复述文本",
    "clarifications": ["低于阈值时的澄清问题"]
  },
  "metadata": { "skill_id": "S-02-001", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 多意图歧义 | E-CON-001 | 附澄清问题列表 | 不重试 | 连续 3 次歧义 |
| 空输入 | E-INP-001 | 拒收 | 不重试 | — |
| 敏感内容 | E-SEC-002 | 移交 S-04-001 | 不重试 | P0 命中即时告警 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 标注请求样本分类正确率 |
| 人设匹配度 | ≥90% | 复述准确+中立性盲评 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：「帮我把这份财报里的关键数字拉出来做个对比表」
期望输出：intent=S-06（经营分析域），confidence≥0.7；若 0.5~0.7 附 clarifications。

## 边界与限制

- 只识别与分类，不执行任务本身
- 置信度 <0.7 必须触发澄清，禁止臆断路由
- 输出保持中立，不附加建议（千行人设红线）

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
