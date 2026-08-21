---
skill.schema: "yyc3-skill/v1"
skill.id: "S-00-003"
skill.name: "基础·通用向量检索.Skill"
skill.domain: "通用基础域"
skill.id_domain: "S-00"
owner.agent: "全族共享"
skill.version: "1.0.0"
skill.level: "L1"
skill.granularity: "原子 Skill"
skill.tags: ["向量检索", "RAG", "统一入口"]
skill.entry: "skills/S-00-003/SKILL.md"
updated_at: "2026-08-20"
---

# 基础·通用向量检索.Skill

> 新建实现：managed 池暂无统一向量检索入口；本 Skill 按规范 4.2 接口契约完整定义，底层对接由基础设施按契约提供。

## 功能概述

家族向量知识库的统一检索入口（召回→重排→组装三段式的 L1 封装）。所有 RAG 类调用必须走本入口，禁止绕过 permission_scope 直连底层（规范 4.2 红线）。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 查询文本 | 是 | string | ≤4KB |
| 2 | top_k | 否 | int | 默认 5，1~20 |
| 3 | permission_scope | 是 | string（权限域标识） | 须为调用 Agent 所属域或授权域 |

来源要求：家族 Agent 运行时；权限要求：scope 须在调用方授权清单内；质量基线：非空查询。

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | permission_scope 合法性校验 | 非法→E-SEC-001 |
| 1 | retrieve | 按 4.2 契约调用 retrieve(query, top_k, scope) | 超时→E-TMO-001 |
| 2 | rerank | 重排并附 rerank_score | — |
| 3 | 组装 | 附 doc_id/chunk_id/section/score/source_path | 来源必注（万物系消费时强制） |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "results": [
      { "doc_id": "", "chunk_id": "", "section": "", "content": "", "score": 0.0, "rerank_score": 0.0, "source_path": "" }
    ]
  },
  "metadata": { "skill_id": "S-00-003", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

置信度=top1 rerank_score。空结果=success（空集非异常）。

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 权限域非法 | E-SEC-001 | 拒绝并告警 | 不重试 | 疑似越权探测→即时告警 |
| 检索超时 | E-TMO-001 | 返回已召回部分 | 退避 2 次 | 重试后仍超时 |
| 置信度过低 | E-CON-001 | 附告警标注 | 不重试 | top1<0.3 且用于决策场景 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 自动化测试通过率 | ≥99% | 200 用例（含 20 越权样本必拒、空结果正常返回） |

<!-- SECTION:usage-examples -->
## 使用示例

```json
{ "query": "YYC³ 质量门禁 阈值", "top_k": 5, "permission_scope": "S-03" }
```
期望输出：status=success，results[] 含 doc_id/section/score/source_path。

## 边界与限制

- 禁止绕过 permission_scope 直连底层向量库（P0 红线）
- 空结果属正常返回，不是异常
- 相似度阈值以下的低质结果会标注，不静默丢弃

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：全族共享（天枢代管准入，宗师代管质量）
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
