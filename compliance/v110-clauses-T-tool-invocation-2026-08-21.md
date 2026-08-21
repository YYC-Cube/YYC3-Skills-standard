<!--
  file: v110-clauses-T-tool-invocation-2026-08-21.md
  description: v1.1.0 复杂工具调用类技能合规检查标准条款细则（T-1 ~ T-4）
  author: 元启·天枢（规范维护）+ 智云·守护（安全审计）
  version: v1.0.0
  created: 2026-08-21
  updated: 2026-08-21
  status: draft
  tags: [v1.1.0],[tool-invocation],[clause],[T-series]
-->

# v1.1.0 复杂工具调用类技能合规检查标准条款细则（T-1 ~ T-4）

> 依据：v1.1.0 草案 B 评审纪要（YYC3-RV-2026-0821-01）第三章
> 性质：v1.1.0 规范正式条款细则草案，待 W7-W8 正式立项后纳入 README.md 正文
> 适用范围：所有声明 `skill.tools` 非空的 Skill（含工具调用的 L1/L2/L3 Skill）

---

## 条款总览

| 条款 ID | 名称 | 核心要求 | 检查方式 | 安全级别 |
| ------- | ---- | -------- | -------- | -------- |
| T-1 | 工具依赖清单 | 元数据声明 tools 字段，与 register_tool 对齐 | 元数据校验器扩展 | 标准 |
| T-2 | 调用链超时预算 | 声明总预算与单工具预算 | 处理逻辑表扩展 | 标准 |
| T-3 | 部分失败语义 | 声明 partial 语义与补偿动作 | 异常处理表扩展 | 标准 |
| T-4 | 幂等性声明 | 写操作工具声明幂等键与重试安全性 | 输入定义表扩展 | P0 强制 |

---

## T-1 工具依赖清单

### 1.1 条款正文

所有含工具调用的 Skill 须在元数据中声明 `skill.tools` 字段，枚举该 Skill 依赖的全部外部工具。每工具须声明名称、风险级别、确认要求，与 v1.0.0 第4.3节 `register_tool` 契约对齐。

### 1.2 元数据字段规范

```yaml
skill.tools:
  type: array
  required: false
  default: []
  description: "Skill 依赖的外部工具清单"
  items:
    type: object
    required: [name, risk_level, confirm_required]
    properties:
      name:
        type: string
        description: "工具名称，与 register_tool 的 name 参数一致"
      risk_level:
        type: string
        enum: [low, medium, high]
        description: "风险级别"
      confirm_required:
        type: string
        enum: [auto, once, always]
        description: "确认要求"
```

**向后兼容**：v1.0.0 元数据无 `tools` 字段时默认 `[]`（纯推理 Skill），不报错。

### 1.3 风险级别约束

| risk_level | confirm_required 下限 | 审计要求 |
| ---------- | -------------------- | -------- |
| low | auto | 可不审计 |
| medium | auto | 建议审计 |
| high | once（强制） | 必须审计（对齐 4.3 register_tool 契约） |

**校验规则**：`risk_level=high` 且 `confirm_required=auto` → P0 违规（强制约束不满足）。

### 1.4 校验器扩展

| 校验项 ID | 检查内容 | 判定 |
| --------- | -------- | ---- |
| C-T1-01 | tools 字段类型为数组 | 非数组 → P1 |
| C-T1-02 | 每条目含 name/risk_level/confirm_required 三字段 | 缺失 → P1 |
| C-T1-03 | risk_level 属于枚举值 | 非法值 → P1 |
| C-T1-04 | confirm_required 属于枚举值 | 非法值 → P1 |
| C-T1-05 | risk_level=high 时 confirm_required ≠ auto | 违规 → P0 |

### 1.5 示例

```yaml
# 含工具调用的 Skill 元数据示例
skill.tools:
  - name: "query_database"
    risk_level: "medium"
    confirm_required: "auto"
  - name: "send_email"
    risk_level: "high"
    confirm_required: "once"
  - name: "delete_record"
    risk_level: "high"
    confirm_required: "always"
```

---

## T-2 调用链超时预算

### 2.1 条款正文

含多工具编排的 Skill（L2 组合 Skill / L3 场景 Skill）须在 SKILL.md 模块二（处理逻辑）中声明调用链超时预算：总预算与每工具的单工具预算，防止级联超时雪崩。

### 2.2 预算计算规则

| 编排模式 | 总预算公式 | 说明 |
| -------- | ---------- | ---- |
| 串行编排 | Σ(单工具预算) × 1.1 | 各工具预算之和 + 10% 编排开销 |
| 并行编排 | max(单工具预算) × 1.1 | 取最大单工具预算 + 10% 编排开销 |
| 混合编排 | max(串行段预算) × 1.1 | 取最长串行段 + 10% 编排开销 |

### 2.3 默认单工具预算

| 层级 | 默认单工具预算 | 可覆盖 |
| ---- | -------------- | ------ |
| L1 | ≤ 5s | 是（在处理逻辑表中声明） |
| L2 | ≤ 30s | 是 |
| L3 | ≤ 120s | 是 |

### 2.4 处理逻辑表扩展

SKILL.md 模块二处理逻辑表新增「超时预算」列：

| 步骤 | 工具 | 编排模式 | 单工具预算 | 说明 |
| ---- | ---- | -------- | ---------- | ---- |
| 1 | query_database | 串行 | 3s | 数据查询 |
| 2 | process_data | 串行 | 5s | 数据处理 |
| 3 | send_email | 串行 | 10s | 发送结果 |
| **总预算** | — | — | **19.8s** | (3+5+10)×1.1 |

### 2.5 超时处理

| 场景 | 处理 | 错误码 |
| ---- | ---- | ------ |
| 单工具超时 | 终止该工具，按 T-3 部分失败语义处理 | E-TOUT-002 |
| 总预算超时 | 终止整个调用链，返回部分结果 | E-TOUT-001 |

### 2.6 校验器扩展

| 校验项 ID | 检查内容 | 判定 |
| --------- | -------- | ---- |
| C-T2-01 | tools 含 ≥2 工具时，处理逻辑表含「超时预算」列 | 缺失 → P1 |
| C-T2-02 | 每工具声明单工具预算 | 缺失 → P1 |
| C-T2-03 | 总预算符合计算规则 | 不符 → P1 |
| C-T2-04 | 单工具预算不超过层级默认上限（L1≤5s/L2≤30s/L3≤120s） | 超限 → P2（可覆盖但需说明） |

### 2.7 错误码

```
E-TOUT-001: 调用链总预算超时 — 整个工具编排链超时终止
E-TOUT-002: 单工具超时 — 单个工具执行超时
```

---

## T-3 部分失败语义

### 3.1 条款正文

含多工具编排的 Skill 须在 SKILL.md 模块四（异常处理）中显式声明部分失败语义：当组合调用中单个工具失败时，须按声明的语义类型处理（fail-fast / best-effort / compensate）。

### 3.2 语义类型定义

| 语义类型 | 行为 | 适用场景 | 补偿要求 |
| -------- | ---- | -------- | -------- |
| fail-fast | 任一工具失败立即终止整个调用链 | 强一致性场景（如金融交易） | 不需补偿（全部回滚） |
| best-effort | 继续执行其余工具，汇总失败项 | 弱一致性场景（如数据聚合） | 不需补偿（部分结果可用） |
| compensate | 执行补偿动作回滚已生效操作 | 需事务性保证的场景（如订单创建+库存扣减） | 必须声明补偿工具与补偿逻辑 |

### 3.3 异常处理表扩展

SKILL.md 模块四异常处理表新增「部分失败」场景行：

| 场景 | 触发条件 | 语义类型 | 补偿动作 | 输出影响 | 错误码 |
| ---- | -------- | -------- | -------- | -------- | ------ |
| 单工具失败 | 组合调用中任一工具返回错误 | fail-fast | 全部回滚 | 无输出 | E-EXEC-001 |
| 单工具失败 | 同上 | best-effort | 无 | 输出含 partial 标注 | E-EXEC-002 |
| 单工具失败 | 同上 | compensate | 执行补偿工具 | 输出含补偿结果 | E-EXEC-003 |

### 3.4 补偿动作声明

选择 `compensate` 语义时，须在异常处理表中声明：

| 声明项 | 内容 |
| ------ | ---- |
| 失败工具 | 触发补偿的工具名称 |
| 补偿工具 | 用于回滚的工具名称 |
| 补偿逻辑 | 回滚操作描述（如"恢复已扣减库存"） |
| 补偿幂等性 | 补偿操作是否幂等（对齐 T-4） |

### 3.5 partial 输出标注

选择 `best-effort` 语义时，输出信封 metadata 须标注：

```json
{
  "metadata": {
    "partial": true,
    "failed_tools": ["send_email"],
    "successful_tools": ["query_database", "process_data"]
  }
}
```

### 3.6 校验器扩展

| 校验项 ID | 检查内容 | 判定 |
| --------- | -------- | ---- |
| C-T3-01 | tools 含 ≥2 工具时，异常表含「部分失败」行 | 缺失 → P1 |
| C-T3-02 | 语义类型属于枚举值 | 非法值 → P1 |
| C-T3-03 | 语义为 compensate 时，含补偿工具与补偿逻辑声明 | 缺失 → P0 |
| C-T3-04 | 语义为 best-effort 时，输出信封含 partial 标注逻辑 | 缺失 → P1 |

### 3.7 安全约束

智云·守护要求：
- 写操作工具的补偿动作须为幂等操作（对齐 T-4）
- 补偿失败触发 P0 告警（不可自动重试补偿，须人工介入）
- 补偿全过程记入 AUDIT 级日志

---

## T-4 幂等性声明

### 4.1 条款正文

所有写操作工具（risk_level=medium/high 且涉及数据修改）须在 SKILL.md 模块一（输入定义）中声明幂等性：是否幂等、幂等键字段。

### 4.2 幂等性字段规范

SKILL.md 模块一输入定义表新增「幂等性」列：

| 参数名 | 类型 | 必填 | 约束 | 来源权限 | 幂等性 |
|--------|------|------|------|----------|--------|
| order_id | string | 是 | UUID | public | idempotent_key |
| amount | number | 是 | >0 | public | — |
| action | string | 是 | create/update/delete | public | idempotent: false（delete） |

幂等性取值：

| 值 | 含义 | 重试策略 |
| -- | ---- | -------- |
| idempotent | 幂等操作，可安全重试 | 允许自动重试（对齐 4.3 失败重试） |
| idempotent_key | 幂等操作，幂等键为指定参数 | 允许自动重试（同幂等键去重） |
| not_idempotent | 非幂等操作 | 禁止自动重试，须人工确认 |

### 4.3 写操作幂等性规则

| 操作类型 | 默认幂等性 | 说明 |
| -------- | ---------- | ---- |
| create（新建） | not_idempotent | 除非有唯一键约束 |
| update（全量更新） | idempotent | 相同输入产生相同结果 |
| update（增量更新） | not_idempotent | 如 count+1 不可重试 |
| delete | idempotent | 删除已删除项无副作用 |
| send（外发消息） | not_idempotent | 除非有幂等键去重 |

### 4.4 元数据 tools 字段扩展

`skill.tools` 每条目可选新增 `idempotent` 字段：

```yaml
skill.tools:
  - name: "create_order"
    risk_level: "high"
    confirm_required: "once"
    idempotent: false          # 非幂等，禁止自动重试
  - name: "update_status"
    risk_level: "medium"
    confirm_required: "auto"
    idempotent: true           # 幂等，可自动重试
  - name: "delete_record"
    risk_level: "high"
    confirm_required: "always"
    idempotent: true
```

### 4.5 校验器扩展

| 校验项 ID | 检查内容 | 判定 |
| --------- | -------- | ---- |
| C-T4-01 | risk_level=medium/high 的写操作工具声明幂等性 | 缺失 → P0 |
| C-T4-02 | idempotent=false 的工具不进入自动重试逻辑 | 违规 → P0 |
| C-T4-03 | idempotent_key 声明时，对应参数存在于输入定义表 | 缺失 → P1 |

### 4.6 安全约束

智云·守护要求：
- **非幂等写操作的重试行为是 P0 安全问题**
- 非幂等工具失败后，须返回错误码并标记 `manual_confirm_required: true`
- 自动重试机制（4.3 失败重试四层保障）须跳过非幂等工具
- 非幂等工具的重试须经人工确认后手动触发

### 4.7 错误码

```
E-IDEMPOTENT-001: 非幂等写操作失败 — 须人工确认后重试，不可自动重试
```

---

## 条款落地影响清单

### 元数据变更

| 字段 | 类型 | 必填 | 默认值 | 影响条款 |
| ---- | ---- | ---- | ------ | -------- |
| skill.tools | array<object> | 否 | [] | T-1 |
| skill.tools[].idempotent | boolean | 否 | — | T-4 |

### SKILL.md 模板变更

| 模块 | 变更内容 | 影响条款 |
| ---- | -------- | -------- |
| 模块一（输入定义） | 新增「幂等性」列 | T-4 |
| 模块二（处理逻辑） | 新增「超时预算」列 | T-2 |
| 模块四（异常处理） | 新增「部分失败」场景行 | T-3 |

### 校验器变更

| 校验器 | 新增校验项 | 影响条款 |
| ------ | ---------- | -------- |
| validate_metadata.py | tools 字段校验 + idempotent 字段校验 | T-1, T-4 |
| audit_skills.py | C-T1-01~05, C-T2-01~04, C-T3-01~04, C-T4-01~03 | T-1~T-4 |

### 错误码扩展

| 错误码 | 含义 | 影响条款 |
| ------ | ---- | -------- |
| E-TOUT-001 | 调用链总预算超时 | T-2 |
| E-TOUT-002 | 单工具超时 | T-2 |
| E-EXEC-001 | fail-fast 终止 | T-3 |
| E-EXEC-002 | best-effort 部分结果 | T-3 |
| E-EXEC-003 | compensate 补偿完成 | T-3 |
| E-IDEMPOTENT-001 | 非幂等写操作失败 | T-4 |

### 与 v1.0.0 第4.3节的对齐关系

| v1.0.0 第4.3节 | v1.1.0 扩展 | 对齐说明 |
| -------------- | ----------- | -------- |
| 参数校验 | T-1 工具依赖清单 | 元数据声明化 |
| 超时控制 | T-2 调用链超时预算 | 从单工具扩展到调用链 |
| 失败重试 | T-3 部分失败语义 + T-4 幂等性 | 重试策略与幂等性绑定 |
| 结果兜底 | T-3 partial 语义 | 部分结果显式标注 |

---

**条款状态**: ✅ 评审通过，细则起草完成
**下一步**: W7-W8 v1.1.0 规范正式立项时纳入 README.md 正文
**责任签字**: 元启·天枢 ✅ | 智云·守护 ✅（T-4 P0 级强制） | 格物·宗师 ✅
