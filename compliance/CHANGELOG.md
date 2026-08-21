# CHANGELOG — YYC³ Skills 标准设计规范

> 本文件记录规范正文的版本变更历史，对齐治理台账 changelog-ledger 字段
> 每次版本变更须走规范 5.1 流程并在此留痕

---

## [v1.1.0-rc1] — 2026-08-21（灰度发布）

### 变更类型

次版本升级（向下兼容新增能力）

### 立项依据

- 立项纪要：YYC3-RA-2026-0821-01
- 评审纪要：YYC3-RV-2026-0821-01
- 预研报告：E-11-v110-research-charter.md（archive-v1.0.0/）

### 新增能力

#### 多模态合规标准（M 系列，4 条款）

- **M-1 输入模态声明**：新增 `skill.modalities` 元数据字段，声明 Skill 支持的输入模态（text/image/audio/video），含逐模态质量基线
- **M-2 模态降级链**：含非 text 模态的 Skill 须声明降级路径（image→text、audio→text），含保真度要求与 E-MOD-001 错误码
- **M-3 内容溯源**：生成类多模态输出须声明 `generation_provenance` 字段（method/sources/model_version），sources.ref 须脱敏
- **M-4 模态合规双扫**：含非 text 模态的 Skill 须声明输入/输出双向安全扫描，扫描结果记入 AUDIT 级日志（P0 强制）

#### 工具调用合规标准（T 系列，4 条款）

- **T-1 工具依赖清单**：新增 `skill.tools` 元数据字段，枚举依赖工具（name/risk_level/confirm_required），risk_level=high 时强制 confirm_required ≥ once（P0）
- **T-2 调用链超时预算**：含多工具编排的 Skill 须声明单工具预算与总预算，含计算规则与 E-TOUT-001/002 错误码
- **T-3 部分失败语义**：含多工具编排的 Skill 须声明部分失败语义（fail-fast/best-effort/compensate），compensate 须声明补偿动作
- **T-4 幂等性声明**：写操作工具须声明幂等性（idempotent/idempotent_key/not_idempotent），非幂等工具禁止自动重试（P0 强制），含 E-IDEMPOTENT-001 错误码

#### 性能门禁草案 C（4 项指标，待校准）

- **P95 响应时长**：草案阈值 L1≤3s / L2≤15s / L3≤120s（不立即生效，待 W9-W10 数据校准）
- **稳定性（成功率）**：连续 7 天 ≥ 99%
- **资源占用**：新增 `skill.resource_budget` 字段（memory_mb/cpu_cores/gpu_memory_mb）
- **并发能力**：新增 `skill.concurrency` 字段（declared_max/degradation_threshold）

#### 校验器 v3（41 项校验）

- **显式分节锚点**：7 个 HTML 注释锚点（`<!-- SECTION:xxx -->`），优先解析，标题正则兜底
- **元数据 schema 路由**：支持 yyc3-skill/v1 + yyc3-skill/v1.1 双版本
- **M 系列校验项**：14 项（C-M1-01~04, C-M2-01~03, C-M3-01~03, C-M4-01~04）
- **T 系列校验项**：16 项（C-T1-01~05, C-T2-01~04, C-T3-01~04, C-T4-01~03）

### 元数据字段变更

| 字段 | 类型 | 必填 | 默认值 | 版本 | 说明 |
| ---- | ---- | ---- | ------ | ---- | ---- |
| skill.modalities | array | 否 | [text] | v1.1.0 | 输入模态声明 |
| skill.tools | array<object> | 否 | [] | v1.1.0 | 工具依赖清单 |
| skill.tools[].idempotent | boolean | 否 | — | v1.1.0 | 工具幂等性声明 |
| skill.resource_budget | object | 否 | — | v1.1.0 | 资源预算声明 |
| skill.concurrency | object | 否 | — | v1.1.0 | 并发能力声明 |

### 错误码新增

| 错误码 | 含义 | 条款 |
| ------ | ---- | ---- |
| E-MOD-001 | 全模态缺失 | M-2 |
| E-TOUT-001 | 调用链总预算超时 | T-2 |
| E-TOUT-002 | 单工具超时 | T-2 |
| E-EXEC-001 | fail-fast 终止 | T-3 |
| E-EXEC-002 | best-effort 部分结果 | T-3 |
| E-EXEC-003 | compensate 补偿完成 | T-3 |
| E-IDEMPOTENT-001 | 非幂等写操作失败 | T-4 |

### 校验器变更

| 维度 | v2 | v3 |
| ---- | -- | -- |
| schema 版本 | yyc3-audit/v2 | yyc3-audit/v3 |
| 元数据 schema 支持 | yyc3-skill/v1 | yyc3-skill/v1 + yyc3-skill/v1.1 |
| 校验项数 | 11 | 41（11 既有 + 14 M 系列 + 16 T 系列） |
| 分节解析 | 标题正则 | 锚点优先 + 标题兜底 |

### 兼容性

- ✅ v1.0.0 现有 22 件 Skill 无需改造（新增字段均有默认值）
- ✅ 校验器 v3 保留 v2 既有 11 项校验逻辑
- ✅ 性能门禁草案 C 不立即生效，待数据校准
- ✅ 显式分节锚点为可选，v1.0.0 遗留文件通过标题正则兜底

### 灰度发布计划

| 阶段 | 周期 | 内容 |
| ---- | ---- | ---- |
| 灰度并行期 | W9-W12 | v2 + v3 并行运行，验证零回归 |
| 锚点迁移 | W11-W12 | 22 件 v1.0.0 Skill 分批补充锚点 |
| 性能采集 | W9-W10 + 阶段二全周期 | 按采集方案执行 |
| 正式发布 | W13 | README.md 合并 + 版本号升级 |

### 责任签字

| 角色 | 签字 | 日期 |
| ---- | ---- | ---- |
| 起草方（元启·天枢） | ✅ | 2026-08-21 |
| 审计方（智云·守护） | ✅ | 2026-08-21 |
| 评测方（格物·宗师） | ✅ | 2026-08-21 |
| 批准方（元启·天枢） | ✅ | 2026-08-21 |

---

## [v1.0.0] — 2026-08-20（正式发布）

### 变更类型

首发版本

### 核心内容

- 建立九大职能域（S-00~S-08）+ 三层能力层级（L1/L2/L3）
- 定义四模块结构（输入定义/处理逻辑/输出规范/异常处理）
- 12 字段元数据 schema（yyc3-skill/v1）
- 11 项校验条款（C3.1~C6）
- 5.1 准入与发布流程（开发→审计→评测→灰度→正式）
- 22 件 Skill 全量通过验收

### 验收结论

- 全量校验：22×11=242 检查全 PASS
- 抽检覆盖：36%（8 件）
- 性能基线：22 件纯逻辑层 P95 最高 0.42ms
- 归档证据：12 文件（archive-v1.0.0/，SHA-256 清单）

---

**变更记录规则**：每次版本变更须走规范 5.1 流程，在本文件追加一条记录，并在治理台账 changelog-ledger 同步登记。
