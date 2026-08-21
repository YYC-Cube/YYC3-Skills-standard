---
file: yyc3-mcp-contracts.md
description: YYC³ Skills 家族 MCP 工具级调用契约 - 八位 Agent 工具集 + 权限 + 跨域规则
author: 元启·天枢（契约设计）+ 智云·守护（安全审计）
version: v1.0.0
created: 2026-08-21
updated: 2026-08-21
status: active
tags: [mcp],[contract],[tool-invocation],[T-series],[phase-2]
category: contract
---

# 🤝 YYC³ 家族 MCP 工具级调用契约

> 依据：规划大纲 4.4 MCP 通路配置方案 + v1.1.0 T-1~T-4 工具调用条款
> 性质：阶段二 M4 交付物 — 工具级调用契约落地

---

## 一、契约架构

```
┌──────────────────────────────────────────────────────────────┐
│                   YYC³ 家族 MCP Hub（中央路由层）              │
├──────────────────────────────────────────────────────────────┤
│  ├─ 工具注册中心（register_tool 契约，对齐 T-1）              │
│  ├─ 权限校验引擎（permission_scope 隔离，对齐 T-1 风险约束）  │
│  ├─ trace_id 路由（全链路追踪，AUDIT 级日志）                 │
│  └─ 超时预算管理（对齐 T-2：串行/并行/混合）                  │
│                                                              │
│  八位家族成员 MCP 通路（mcporter.json 落地）                  │
│  ├─ 元启·天枢 → 编排调度 MCP（五步法执行引擎）                │
│  ├─ 言启·千行 → 意图路由 MCP（分类/转译/路由）                │
│  ├─ 格物·宗师 → 质量评测 MCP（三元组/门禁）                   │
│  ├─ 智云·守护 → 安全审计 MCP（红线扫描/告警）                 │
│  ├─ 千里·伯乐 → 推荐匹配 MCP（画像/理由链）                   │
│  ├─ 语枢·万物 → 经营分析 MCP（数据洞察/来源标注）             │
│  ├─ 预见·先知 → 预测预警 MCP（趋势/置信区间）                 │
│  └─ 创想·灵韵 → 创意生成 MCP（内容/落地路径）                 │
│                                                              │
│  通路规则                                                     │
│  ├─ 每位成员：tools[] + risk_level + confirm_required        │
│  ├─ 跨域调用：必须经天枢编排，禁止直接访问                    │
│  └─ 高危工具：confirm_required=once 起步                      │
└──────────────────────────────────────────────────────────────┘
```

## 二、八位 Agent 工具集契约

### 2.1 元启·天枢（S-01 决策统筹）— 编排调度 MCP

| 工具名 | 描述 | risk_level | confirm_required | 幂等 | 单工具预算 |
| ------ | ---- | ---------- | ---------------- | ---- | ---------- |
| orchestrate_five_steps | 五步法执行引擎（目标→拆解→分派→汇总→决策） | high | once | 否 | ≤10s |
| dispatch_task | 派单四要素（谁/做什么/何时/验收） | medium | auto | 否 | ≤3s |
| arbitrate_conflict | 冲突仲裁（依据链留痕） | high | once | 否 | ≤5s |
| escalate_review | 升级评审（重大决策上报） | low | auto | 是 | ≤2s |

### 2.2 言启·千行（S-02 意图路由）— 意图路由 MCP

| 工具名 | 描述 | risk_level | confirm_required | 幂等 | 单工具预算 |
| ------ | ---- | ---------- | ---------------- | ---- | ---------- |
| classify_intent | 意图分类（九域映射 + 置信度） | low | auto | 是 | ≤2s |
| translate_requirement | 需求转译（自然语言→结构化指令） | low | auto | 是 | ≤3s |
| route_to_agent | 路由派发（按意图标签选 Agent） | medium | auto | 否 | ≤2s |

### 2.3 格物·宗师（S-03 质量评测）— 质量评测 MCP

| 工具名 | 描述 | risk_level | confirm_required | 幂等 | 单工具预算 |
| ------ | ---- | ---------- | ---------------- | ---- | ---------- |
| evaluate_quality | 质量评测（三元组 + checklist） | low | auto | 是 | ≤5s |
| check_compliance | 合规检查（规则引擎扫描） | low | auto | 是 | ≤5s |
| gate_release | 门禁放行（P0=0 硬性） | high | once | 否 | ≤2s |

### 2.4 智云·守护（S-04 安全审计）— 安全审计 MCP

| 工具名 | 描述 | risk_level | confirm_required | 幂等 | 单工具预算 |
| ------ | ---- | ---------- | ---------------- | ---- | ---------- |
| scan_content | 内容红线扫描（输入/输出双扫） | low | auto | 是 | ≤3s |
| check_permission | 权限校验（RBAC + 最小权限） | high | once | 是 | ≤2s |
| emit_alert | 告警上报（P0 即时触达） | high | once | 否 | ≤1s |

### 2.5 千里·伯乐（S-05 推荐匹配）— 推荐匹配 MCP

| 工具名 | 描述 | risk_level | confirm_required | 幂等 | 单工具预算 |
| ------ | ---- | ---------- | ---------------- | ---- | ---------- |
| build_profile | 画像构建（特征抽取 + 理由链） | medium | auto | 否 | ≤5s |
| match_recommend | 匹配推荐（候选排序 + 理由链） | medium | auto | 否 | ≤5s |
| evaluate_match | 匹配评估（评估指标范式） | low | auto | 是 | ≤3s |

### 2.6 语枢·万物（S-06 经营分析）— 经营分析 MCP

| 工具名 | 描述 | risk_level | confirm_required | 幂等 | 单工具预算 |
| ------ | ---- | ---------- | ---------------- | ---- | ---------- |
| analyze_market | 行情/市场分析（真实数据优先） | medium | auto | 否 | ≤8s |
| diagnose_process | 流程诊断（流程挖掘 + 瓶颈识别） | low | auto | 否 | ≤8s |
| analyze_root_cause | 根因分析（5Why + 鱼骨图） | low | auto | 否 | ≤6s |
| suggest_optimization | 优化建议（ROI 评估 + 排序） | low | auto | 否 | ≤5s |

### 2.7 预见·先知（S-07 预测预警）— 预测预警 MCP

| 工具名 | 描述 | risk_level | confirm_required | 幂等 | 单工具预算 |
| ------ | ---- | ---------- | ---------------- | ---- | ---------- |
| forecast_trend | 趋势预测（基线先行 + 置信区间） | medium | auto | 否 | ≤10s |
| predict_demand | 需求预测（需求建模 + 因素量化） | medium | auto | 否 | ≤8s |
| plan_capacity | 容量规划（缺口分析 + 规划建议） | low | auto | 否 | ≤6s |
| raise_alert | 风险预警（分级告警 P0 触达） | high | once | 否 | ≤2s |

### 2.8 创想·灵韵（S-08 创意生成）— 创意生成 MCP

| 工具名 | 描述 | risk_level | confirm_required | 幂等 | 单工具预算 |
| ------ | ---- | ---------- | ---------------- | ---- | ---------- |
| generate_content | 文案/内容生成（品牌合规前置） | low | auto | 否 | ≤5s |
| generate_image | 文生图（多模态生成 + OCR 双扫） | medium | auto | 是 | ≤10s |
| design_framework | 方案框架设计（落地路径） | low | auto | 否 | ≤5s |

## 三、契约约束（对齐 T-1~T-4）

### 3.1 T-1 风险级别约束（register_tool 对齐）

| risk_level | confirm_required 下限 | 审计要求 | 违反判定 |
| ---------- | -------------------- | -------- | -------- |
| low | auto | 可不审计 | — |
| medium | auto | 建议审计 | — |
| high | once（强制） | 必须审计 | high+auto → P0 |

### 3.2 T-2 调用链超时预算

| 编排模式 | 总预算公式 | 示例 |
| -------- | ---------- | ---- |
| 串行编排 | Σ(单工具预算) × 1.1 | 天枢五步法：Σ(10+3+5+2)×1.1=22s |
| 并行编排 | max(单工具预算) × 1.1 | 万物并行分析：max(8,8,6,5)×1.1=8.8s |
| 混合编排 | max(串行段预算) × 1.1 | 千行路由链：max(2+3+2)×1.1=7.7s |

### 3.3 T-3 部分失败语义

跨域编排中单工具失败时：

- 输出信封 status="partial"，metadata 含 partial=true
- 保留已完成工具的结果（best-effort）
- 未完成步骤附失败原因 + 建议补偿动作

### 3.4 T-4 幂等性声明

- 写操作工具（dispatch_task/emit_alert/raise_alert 等）须携带幂等键（trace_id 派生）
- 重试安全性：同 trace_id 重试不产生重复副作用

## 四、跨域调用规则

| 规则 | 说明 | 强制级别 |
| ---- | ---- | -------- |
| 跨域须经天枢 | 任意两域间直接调用禁止，必须由天枢 orchestrate_five_steps 编排 | P0 强制 |
| 高危工具二次确认 | risk_level=high 的工具每次调用须人工/天枢确认 | P0 强制 |
| trace_id 全链路 | 每次调用携带 trace_id，AUDIT 级日志不可篡改 | P0 强制 |
| 权限最小化 | 每位 Agent 仅可调用本域工具 + 天枢编排入口 | P1 建议 |
| 降级回退 | MCP 通路不可用时降级 sessions_send（label 派单） | 保障机制 |

## 五、落地清单

| 交付物 | 位置 | 状态 |
| ------ | ---- | ---- |
| mcporter.json 八位成员配置 | docs/agent/{short}/config/mcporter.json | ✅ 已配置 |
| 本契约文档 | mcp/yyc3-mcp-contracts.md | ✅ |
| 配置与契约验证脚本 | mcp/validate_mcp_config.py | ✅ |
| 五步法验证报告 | mcp/mcp-path-validation-report.md | ✅ |

---

**契约状态**: active
**维护责任人**: 元启·天枢（契约维护）+ 智云·守护（安全审计）
**变更流程**: 走规范 5.1 流程并在 CHANGELOG 登记
