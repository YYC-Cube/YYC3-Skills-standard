<!--
  file: v110-incremental-spec-package-2026-08-21.md
  description: v1.1.0 规范增量包（README.md 正文合并底稿）
  author: 元启·天枢（规范维护）
  version: v1.1.0-rc1
  created: 2026-08-21
  updated: 2026-08-21
  status: draft
  tags: [v1.1.0],[incremental-spec],[README-merge-draft]
-->

# v1.1.0 规范增量包

> 性质：README.md 正文合并底稿，W13 正式发布时合并入 README.md
> 依据：v1.1.0 立项纪要 YYC3-RA-2026-0821-01
> 合并原则：保留 v1.0.0 既有章节，新增 v1.1.0 扩展章节，向下兼容

---

## 增量合并说明

本文件汇总 v1.1.0 全部增量内容，按 README.md 章节结构组织，W13 正式发布时按以下规则合并：

| 合并类型 | 说明 | 示例 |
| -------- | ---- | ---- |
| 新增章节 | 在 README.md 既有章节后追加 | 第3.5节 多模态合规 |
| 扩展表格 | 在既有表格行后追加 | 附录C 元数据字段表新增 modalities/tools |
| 修订段落 | 既有段落内容扩展（保留原文） | 第4.3节工具调用扩展 T-1~T-4 |
| 附录新增 | 新增附录 | 附录E v1.1.0 错误码扩展 |

---

## 一、第3章 设计规范扩展

### 3.5 多模态合规标准（v1.1.0 新增）

> 依据：M-1~M-4 条款细则（compliance/v110-clauses-M-multimodal-2026-08-21.md）

所有声明非 text 模态输入/输出的 Skill 须遵守以下四项条款：

#### 3.5.1 M-1 输入模态声明

Skill 元数据须声明 `skill.modalities` 字段，枚举支持的输入模态。每模态须在 SKILL.md 模块一声明质量基线（分辨率/采样率/时长/位深）。

```yaml
skill.modalities:
  type: array
  default: [text]
  items:
    type: string
    enum: [text, image, audio, video]
```

纯 text Skill 可不声明（默认 `[text]`）。

#### 3.5.2 M-2 模态降级链

含非 text 模态的 Skill 须在模块四异常处理表中声明模态降级链：触发条件、降级路径、保真度要求、错误码（E-MOD-001 全模态缺失）。

#### 3.5.3 M-3 内容溯源

生成类多模态输出的 Skill 须在输出信封 metadata 中声明 `generation_provenance` 字段：method（synthesized/retrieved/mixed）、sources、model_version。sources.ref 字段须脱敏。

#### 3.5.4 M-4 模态合规双扫

含非 text 模态的 Skill 须声明输入扫描与输出扫描双向覆盖。扫描结果记入 AUDIT 级日志。未声明扫描的 Skill 禁止发布（P0 强制）。

### 3.6 工具调用合规标准（v1.1.0 新增）

> 依据：T-1~T-4 条款细则（compliance/v110-clauses-T-tool-invocation-2026-08-21.md）

所有含工具调用的 Skill 须遵守以下四项条款：

#### 3.6.1 T-1 工具依赖清单

Skill 元数据须声明 `skill.tools` 字段，枚举依赖工具。每工具声明 name、risk_level（low/medium/high）、confirm_required（auto/once/always）。risk_level=high 时强制 confirm_required ≥ once（P0）。

#### 3.6.2 T-2 调用链超时预算

含多工具编排的 Skill 须在模块二处理逻辑表中声明「超时预算」列：单工具预算 + 总预算。总预算计算规则：串行=Σ(单工具)×1.1；并行=max(单工具)×1.1。错误码：E-TOUT-001（总预算超时）、E-TOUT-002（单工具超时）。

#### 3.6.3 T-3 部分失败语义

含多工具编排的 Skill 须在模块四异常处理表中声明部分失败语义：fail-fast（立即终止）/best-effort（继续执行，输出含 partial 标注）/compensate（执行补偿动作）。compensate 语义须声明补偿工具与补偿逻辑，补偿失败触发 P0 告警。

#### 3.6.4 T-4 幂等性声明

所有写操作工具（risk_level=medium/high 且涉及数据修改）须在模块一输入定义表中声明幂等性：idempotent/idempotent_key/not_idempotent。非幂等工具禁止自动重试，须人工确认（P0 强制）。错误码：E-IDEMPOTENT-001。

---

## 二、第4章 核心模块规范扩展

### 4.3 工具调用规范（v1.1.0 扩展）

v1.0.0 第4.3节定义了工具调用的四层保障（参数校验、超时控制、失败重试、结果兜底）。v1.1.0 在此基础上扩展：

| v1.0.0 第4.3节 | v1.1.0 扩展 | 对齐条款 |
| -------------- | ----------- | -------- |
| 参数校验 | T-1 工具依赖清单（元数据声明化） | T-1 |
| 超时控制 | T-2 调用链超时预算（从单工具扩展到调用链） | T-2 |
| 失败重试 | T-3 部分失败语义 + T-4 幂等性（重试策略与幂等性绑定） | T-3, T-4 |
| 结果兜底 | T-3 partial 语义（部分结果显式标注） | T-3 |

### 4.5 性能门禁（v1.1.0 扩展）

v1.0.0 第4.5节定义了基础性能门禁。v1.1.0 扩展四项指标：

| 指标 | v1.0.0 | v1.1.0 草案（待校准） | 校准周期 |
| ---- | ------ | -------------------- | -------- |
| P95 响应时长 | 未明确 | L1≤3s / L2≤15s / L3≤120s | W9-W10 + 阶段二全周期 |
| 稳定性（成功率） | 未明确 | 连续 7 天 ≥ 99% | 同上 |
| 资源占用 | 未明确 | 单次调用峰值内存 ≤ 声明预算 | 同上 |
| 并发能力 | 未明确 | 声明并发度下 P95 不劣化 >20% | 同上 |

**生效规则**：草案阈值不立即生效，待 2027-02 两季度数据校准后正式化（走规范 5.1 流程）。校准前按 v1.0.0 第4.5节既有门禁执行。

**元数据扩展**：

```yaml
skill.resource_budget:
  memory_mb: number       # 单次调用峰值内存预算
  cpu_cores: number       # CPU 核心数预算
  gpu_memory_mb: number   # GPU 显存预算（多模态 Skill 必填）

skill.concurrency:
  declared_max: integer           # 声明最大并发度
  degradation_threshold: number   # P95 劣化阈值（默认 1.2）
```

---

## 三、第5章 治理机制扩展

### 5.1 Skill 准入与发布流程（v1.1.0 扩展）

v1.0.0 第5.1节五阶段流程不变，v1.1.0 扩展准入要求：

| 阶段 | v1.0.0 准入 | v1.1.0 扩展（适用时） |
| ---- | ----------- | -------------------- |
| 1. 开发 | 四模块齐备、元数据校验通过 | + modalities/tools 字段声明（适用时）+ 显式分节锚点（建议） |
| 2. 安全审计 | P0 安全问题清零 | + M-4 模态合规双扫校验（多模态 Skill）+ T-4 幂等性校验（工具调用 Skill） |
| 3. 质量评测 | 4.5 门禁指标全部达标 | + M/T 条款专项校验（30 项） |
| 4. 灰度发布 | ≥7 天或 ≥100 次调用 | + 性能门禁草案 C 数据采集（并行） |
| 5. 正式发布 | 资产库可检索 | + schema 版本 `yyc3-skill/v1.1` 可选声明 |

### 5.5 规范迭代机制（v1.1.0 新增）

规范本身的迭代走 5.1 流程，增加以下约束：

| 迭代类型 | 流程 | 留痕 |
| -------- | ---- | ---- |
| 主版本（破坏性变更） | 5.1 全流程 + 专项评审 | 立项纪要 + 公告 + 归档快照 |
| 次版本（向下兼容新增） | 5.1 全流程 | 立项纪要 + 公告 + CHANGELOG |
| 修订号（缺陷修复） | 元启·天枢批准即可 | CHANGELOG 条目 |

---

## 四、附录扩展

### 附录C 元数据字段校验摘要（v1.1.0 扩展）

在 v1.0.0 附录C 表格后追加：

| 字段 | 必填 | 类型 | 取值域/格式 | 版本 |
| ---- | ---- | ---- | ----------- | ---- |
| skill.modalities | 否 | array | [text, image, audio, video] 子集；默认 [text] | v1.1.0 |
| skill.tools | 否 | array<object> | 默认 []；每条目含 name/risk_level/confirm_required | v1.1.0 |
| skill.tools[].idempotent | 否 | boolean | true/false | v1.1.0 |
| skill.resource_budget | 否 | object | 含 memory_mb/cpu_cores/gpu_memory_mb | v1.1.0 |
| skill.concurrency | 否 | object | 含 declared_max/degradation_threshold | v1.1.0 |

**schema 版本声明**：

| skill.schema 值 | 适用版本 | 说明 |
| --------------- | -------- | ---- |
| yyc3-skill/v1 | v1.0.0 | 既有 Skill 默认 |
| yyc3-skill/v1.1 | v1.1.0 | 新建 Skill 建议声明（启用 v1.1 校验） |

### 附录D 标准错误码表（v1.1.0 扩展）

在 v1.0.0 附录D 表格后追加：

| 前缀 | 类别 | 示例 | 版本 |
| ---- | ---- | ---- | ---- |
| E-MOD | 模态异常 | E-MOD-001 全模态缺失 | v1.1.0 |
| E-TOUT | 调用链超时 | E-TOUT-001 总预算超时；E-TOUT-002 单工具超时 | v1.1.0 |
| E-EXEC | 执行部分失败 | E-EXEC-001 fail-fast 终止；E-EXEC-002 best-effort 部分结果；E-EXEC-003 compensate 补偿完成 | v1.1.0 |
| E-IDEMPOTENT | 幂等性违规 | E-IDEMPOTENT-001 非幂等写操作失败 | v1.1.0 |

### 附录E 校验器条款对照表（v1.1.0 新增）

| 校验项 ID | 内容 | 判定 | 来源条款 | 适用条件 |
| --------- | ---- | ---- | -------- | -------- |
| C-M1-01~04 | modalities 字段校验 | 缺失/非法 → P1 | M-1 | modalities 含非 text |
| C-M2-01~03 | 降级链校验 | 缺失 → P1 | M-2 | modalities 含非 text |
| C-M3-01~03 | 溯源字段校验 | 缺失 → P1；含敏感 → P0 | M-3 | 生成类多模态输出 |
| C-M4-01~04 | 双向扫描校验 | 缺失 → P0 | M-4 | modalities 含非 text |
| C-T1-01~05 | tools 字段校验 | 缺失/非法 → P1；high+auto → P0 | T-1 | tools 非空 |
| C-T2-01~04 | 超时预算校验 | 缺失 → P1；超限 → P2 | T-2 | tools 含 ≥2 工具 |
| C-T3-01~04 | 部分失败语义校验 | 缺失 → P1；compensate 缺补偿 → P0 | T-3 | tools 含 ≥2 工具 |
| C-T4-01~03 | 幂等性校验 | 缺失 → P0；违规重试 → P0 | T-4 | 写操作工具 |

### 附录F 显式分节锚点规范（v1.1.0 新增）

SKILL.md 文件中每个标准章节须在标题前添加 HTML 注释锚点：

| 锚点名 | 对应章节 |
| ------ | -------- |
| `<!-- SECTION:input-definition -->` | 模块一：输入定义 |
| `<!-- SECTION:processing-logic -->` | 模块二：处理逻辑 |
| `<!-- SECTION:output-specification -->` | 模块三：输出规范 |
| `<!-- SECTION:exception-handling -->` | 模块四：异常处理 |
| `<!-- SECTION:usage-examples -->` | 使用示例 |
| `<!-- SECTION:boundaries-limitations -->` | 边界与限制 |
| `<!-- SECTION:maintenance-notes -->` | 维护说明 |

**兼容性**：无锚点的 v1.0.0 遗留 SKILL.md 通过标题正则兜底解析。v1.2.0 起无锚点视为 P2 问题。

---

## 五、版本号与发布信息（W13 合并到 README.md 头部）

```markdown
> 正式版 v1.1.0 | 适配家族 Agent 分化体系 + 多模态 + 工具调用 | 面向企业级智能应用
>
> 发布日期：2026-XX-XX（W13 正式发布时填写）| 状态：灰度发布（W9-W12）
> 维护责任人：元启·天枢（规范本身）· 格物·宗师（标准迭代）· 智云·守护（安全条款）
>
> 上一版本：v1.0.0（2026-08-20）
> 本次变更类型：次版本升级（向下兼容新增）
```

---

**增量包状态**: ✅ 起草完成，待 W13 正式发布时合并到 README.md
**合并责任**: 元启·天枢
**验证要求**: 合并后须通过校验器 v3 全量校验 + v1.0.0 既有校验项零回归
