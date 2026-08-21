<!--
  file: audit-skills-v3-spec-2026-08-21.md
  description: 校验器 v3 开发规格（显式分节 + M/T 条款校验）
  author: 外部工程师（开发）+ 元启·天枢（规范）+ 格物·宗师（校验项）
  version: v1.0.0
  created: 2026-08-21
  updated: 2026-08-21
  status: draft
  tags: [v1.1.0],[auditor-v3],[explicit-section],[M-clauses],[T-clauses]
-->

# 校验器 v3 开发规格（显式分节 + M/T 条款校验）

> 依据：v1.1.0 草案 A/B 评审纪要 + v1.0.0 校验器实践暴露的结构解析健壮性问题
> 性质：v1.1.0 规范配套校验器开发规格，W7-W8 v1.1.0 正式立项后实施
> 开发周期：W5-W6 设计规格 → W7-W8 配合 v1.1.0 立项同步开发 → W9-W10 上线

---

## 一、v2 → v3 升级动因

### 1.1 v2 已知问题

| 问题 | 现状（v2） | 影响 | v3 解决方案 |
| ---- | ---------- | ---- | ------------ |
| section() 依赖标题正则 | `re.search(rf"^##+ {title}[^\n]*$")` | 标题写法变体（如含空格、Emoji、Markdown 强调）导致解析失败 | 显式分节标记（HTML 注释锚点） |
| 章节标题变体容错差 | 「模块四：异常处理」与「模块四 - 异常处理」不等价 | 章节缺失误判 | 锚点优先 + 标题正则兜底 |
| 元数据 schema 固定 v1 | 仅支持 yyc3-skill/v1 | v1.1.0 新增 modalities/tools 等字段无法校验 | schema 版本路由（v1 / v1.1） |
| 条款覆盖 v1.0.0 only | 11 条校验项 | v1.1.0 新增 M/T 共 8 条条款无校验 | 新增 C-M1~C-M4, C-T1~C-T4 共 30 项 |
| 输出格式无 schema 版本 | audit-result.json 无 schema_version 字段 | 版本混淆 | 新增 schema: "yyc3-audit/v3" |

### 1.2 v3 升级目标

| 维度 | v2 | v3 |
| ---- | -- | -- |
| schema 版本 | yyc3-audit/v2 | yyc3-audit/v3 |
| 元数据 schema 支持 | yyc3-skill/v1 | yyc3-skill/v1 + yyc3-skill/v1.1 |
| 校验项数 | 11 | 11 + 30（M/T 扩展）= 41 |
| 分节解析 | 标题正则 | 锚点优先 + 标题兜底 |
| 输出格式 | JSON + Markdown 台账 | JSON + Markdown 台账 + HTML 报告 |

---

## 二、显式分节标记规范

### 2.1 锚点格式

SKILL.md 文件中每个标准章节须在标题前添加 HTML 注释锚点：

```markdown
<!-- SECTION:input-definition -->
## 模块一：输入定义

...

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

...

<!-- SECTION:output-specification -->
## 模块三：输出规范

...

<!-- SECTION:exception-handling -->
## 模块四：异常处理

...

<!-- SECTION:usage-examples -->
## 使用示例

...

<!-- SECTION:boundaries-limitations -->
## 边界与限制

...

<!-- SECTION:maintenance-notes -->
## 维护说明

...
```

### 2.2 锚点命名规范

| 锚点名 | 对应章节 | v2 校验项 | v3 校验项 |
| ------ | -------- | --------- | --------- |
| `input-definition` | 模块一：输入定义 | C3.2 | C3.2 + C-T4（幂等性列） |
| `processing-logic` | 模块二：处理逻辑 | C3.2 + C3.2.2 | C3.2 + C3.2.2 + C-T2（超时预算列） |
| `output-specification` | 模块三：输出规范 | C3.2 + C3.2.3 | C3.2 + C3.2.3 + C-M3（generation_provenance） |
| `exception-handling` | 模块四：异常处理 | C3.2 + C3.2.4 | C3.2 + C3.2.4 + C-M2（模态降级）+ C-T3（部分失败） |
| `usage-examples` | 使用示例 | C3.4a | C3.4a |
| `boundaries-limitations` | 边界与限制 | C3.4b | C3.4b |
| `maintenance-notes` | 维护说明 | C3.4c | C3.4c |

### 2.3 锚点解析逻辑

```python
def section_v3(text, anchor_name):
    """v3 分节解析：锚点优先，标题正则兜底"""
    # 优先方案：HTML 注释锚点
    pattern = rf"<!--\s*SECTION:{re.escape(anchor_name)}\s*-->\s*\n(.*?)(?=<!--\s*SECTION:|\Z)"
    match = re.search(pattern, text, re.S)
    if match:
        return match.group(1)
    
    # 兜底方案：标题正则（对齐 v2 section() 函数）
    title_map = {
        "input-definition": ["模块一：输入定义", "模块一:输入定义", "模块一 - 输入定义"],
        "processing-logic": ["模块二：处理逻辑", "模块二:处理逻辑", "模块二 - 处理逻辑"],
        # ... 其余章节同理
    }
    for title in title_map.get(anchor_name, []):
        match = re.search(rf"^##+\s*{re.escape(title)}[^\n]*$", text, re.M)
        if match:
            nxt = re.search(r"^##+\s", text[match.end():], re.M)
            return match.group(0) + text[match.end():match.end() + (nxt.start() if nxt else len(text))]
    
    return None
```

### 2.4 兼容性策略

| 场景 | v3 行为 | 说明 |
| ---- | ------- | ---- |
| SKILL.md 含锚点 | 锚点解析 | 优先方案 |
| SKILL.md 无锚点（v1.0.0 遗留） | 标题正则兜底 | 兼容 v1.0.0 |
| 锚点与标题都不匹配 | 返回 None + 警告 | P1 问题（建议补充锚点） |

### 2.5 迁移计划

| 阶段 | 任务 | 周期 |
| ---- | ---- | ---- |
| v3 上线 | 校验器支持锚点解析 + 标题兜底 | W9-W10 |
| v1.0.0 Skill 迁移 | 22 件 v1.0.0 Skill 补充锚点 | W11-W12 |
| v1.1.0 新 Skill | 新建 Skill 须含锚点 | W11+ |
| 锚点强制 | v1.2.0 起，无锚点视为 P2 问题 | v1.2.0 |

---

## 三、元数据 schema v1.1 支持

### 3.1 schema 版本路由

```python
def validate_metadata_v3(frontmatter):
    """v3 元数据校验：根据 schema 版本路由"""
    schema_version = frontmatter.get("skill.schema", "yyc3-skill/v1")
    
    if schema_version == "yyc3-skill/v1":
        # v1.0.0 校验逻辑（对齐 validate_metadata.py）
        return validate_v1(frontmatter)
    elif schema_version == "yyc3-skill/v1.1":
        # v1.1.0 扩展校验
        return validate_v1_1(frontmatter)
    else:
        return [f"未知 schema 版本: {schema_version}"]

def validate_v1_1(frontmatter):
    """v1.1.0 扩展校验"""
    errors = validate_v1(frontmatter)  # 先跑 v1.0.0 校验
    
    # M-1: modalities 字段
    errors.extend(validate_modalities(frontmatter))
    
    # T-1: tools 字段
    errors.extend(validate_tools(frontmatter))
    
    # 草案 C: resource_budget 字段
    errors.extend(validate_resource_budget(frontmatter))
    
    # 草案 C: concurrency 字段
    errors.extend(validate_concurrency(frontmatter))
    
    return errors
```

### 3.2 v1.1 新增字段校验规则

#### M-1 modalities 校验

```python
def validate_modalities(fm):
    errors = []
    modalities = fm.get("skill.modalities", ["text"])  # 默认 [text]
    
    # C-M1-01: 类型为数组
    if not isinstance(modalities, list):
        errors.append("C-M1-01: modalities 必须为数组")
        return errors
    
    # C-M1-02: 元素属于枚举
    valid = {"text", "image", "audio", "video"}
    for m in modalities:
        if m not in valid:
            errors.append(f"C-M1-02: modalities 含非法值 {m}")
    
    return errors
```

#### T-1 tools 校验

```python
def validate_tools(fm):
    errors = []
    tools = fm.get("skill.tools", [])  # 默认 []
    
    for i, tool in enumerate(tools):
        # C-T1-02: 三必填字段
        for field in ["name", "risk_level", "confirm_required"]:
            if field not in tool:
                errors.append(f"C-T1-02: tools[{i}] 缺失字段 {field}")
        
        # C-T1-03: risk_level 枚举
        if tool.get("risk_level") not in {"low", "medium", "high"}:
            errors.append(f"C-T1-03: tools[{i}].risk_level 非法值")
        
        # C-T1-04: confirm_required 枚举
        if tool.get("confirm_required") not in {"auto", "once", "always"}:
            errors.append(f"C-T1-04: tools[{i}].confirm_required 非法值")
        
        # C-T1-05: high 强制 confirm_required ≥ once
        if tool.get("risk_level") == "high" and tool.get("confirm_required") == "auto":
            errors.append(f"C-T1-05: tools[{i}] risk_level=high 不可 confirm_required=auto（P0）")
    
    return errors
```

---

## 四、校验项清单（v3 完整）

### 4.1 v2 既有校验项（11 项，保留）

| 校验项 ID | 内容 | v3 变化 |
| --------- | ---- | ------- |
| C3.1 | 元数据校验 | 扩展支持 v1.1 schema |
| C3.2 | 四模块存在 | 改用锚点解析 |
| C3.2.2 | 首节点安全校验 | 不变 |
| C3.2.3 | 输出信封五字段 | 不变 |
| C3.2.4 | 异常分类显式 | 改用锚点解析 |
| C3.3 | 命名正则 | 不变 |
| C3.4a | 使用示例 | 改用锚点解析 |
| C3.4b | 边界与限制 | 改用锚点解析 |
| C3.4c | 维护说明 | 改用锚点解析 |
| C4.5 | 门禁阈值声明 | 不变 |
| C6 | 风格关键词 | 不变 |

### 4.2 v3 新增 M 系列校验项（14 项）

| 校验项 ID | 内容 | 判定 | 来源条款 |
| --------- | ---- | ---- | -------- |
| C-M1-01 | modalities 字段类型为数组 | 非数组 → P1 | M-1 |
| C-M1-02 | 每元素属于枚举值 | 含非法值 → P1 | M-1 |
| C-M1-03 | modalities 含非 text 时，模块一含模态质量基线 | 缺失 → P1 | M-1 |
| C-M1-04 | 纯 text Skill 声明 modalities=[text] 或不声明 | — | M-1 |
| C-M2-01 | modalities 含非 text 时，异常表含「模态缺失」行 | 缺失 → P1 | M-2 |
| C-M2-02 | 降级路径合法 | 非法路径 → P1 | M-2 |
| C-M2-03 | 纯 text Skill 可豁免降级链声明 | — | M-2 |
| C-M3-01 | 生成类多模态输出时，metadata 含 generation_provenance | 缺失 → P1 | M-3 |
| C-M3-02 | generation_provenance.method 属于枚举值 | 非法值 → P1 | M-3 |
| C-M3-03 | sources 中 ref 字段已脱敏 | 含敏感信息 → P0 | M-3 |
| C-M4-01 | modalities 含非 text 时，SKILL.md 含模态扫描声明 | 缺失 → P0 | M-4 |
| C-M4-02 | 输入扫描覆盖所有声明的非 text 模态 | 遗漏 → P0 | M-4 |
| C-M4-03 | 输出为生成类多模态时，含输出扫描声明 | 缺失 → P0 | M-4 |
| C-M4-04 | 扫描结果记入 AUDIT 级日志 | 缺失 → P0 | M-4 |

### 4.3 v3 新增 T 系列校验项（16 项）

| 校验项 ID | 内容 | 判定 | 来源条款 |
|---------|------|------|---------|
| C-T1-01 | tools 字段类型为数组 | 非数组 → P1 | T-1 |
| C-T1-02 | 每条目含 name/risk_level/confirm_required | 缺失 → P1 | T-1 |
| C-T1-03 | risk_level 属于枚举值 | 非法值 → P1 | T-1 |
| C-T1-04 | confirm_required 属于枚举值 | 非法值 → P1 | T-1 |
| C-T1-05 | risk_level=high 时 confirm_required ≠ auto | 违规 → P0 | T-1 |
| C-T2-01 | tools 含 ≥2 工具时，处理逻辑表含「超时预算」列 | 缺失 → P1 | T-2 |
| C-T2-02 | 每工具声明单工具预算 | 缺失 → P1 | T-2 |
| C-T2-03 | 总预算符合计算规则 | 不符 → P1 | T-2 |
| C-T2-04 | 单工具预算不超过层级默认上限 | 超限 → P2 | T-2 |
| C-T3-01 | tools 含 ≥2 工具时，异常表含「部分失败」行 | 缺失 → P1 | T-3 |
| C-T3-02 | 语义类型属于枚举值 | 非法值 → P1 | T-3 |
| C-T3-03 | 语义为 compensate 时，含补偿工具与补偿逻辑声明 | 缺失 → P0 | T-3 |
| C-T3-04 | 语义为 best-effort 时，输出信封含 partial 标注逻辑 | 缺失 → P1 | T-3 |
| C-T4-01 | risk_level=medium/high 的写操作工具声明幂等性 | 缺失 → P0 | T-4 |
| C-T4-02 | idempotent=false 的工具不进入自动重试逻辑 | 违规 → P0 | T-4 |
| C-T4-03 | idempotent_key 声明时，对应参数存在于输入定义表 | 缺失 → P1 | T-4 |

### 4.4 校验项总数

| 类别 | 数量 | 说明 |
| ---- | ---- | ---- |
| v2 既有 | 11 | 保留，部分改用锚点解析 |
| M 系列 | 14 | 多模态条款校验 |
| T 系列 | 16 | 工具调用条款校验 |
| **合计** | **41** | — |

---

## 五、输出格式规范

### 5.1 audit-result.json v3 格式

```json
{
  "schema": "yyc3-audit/v3",
  "audit_date": "2026-XX-XXTXX:XX:XX",
  "skills_audited": 22,
  "metadata_schema_versions": {
    "yyc3-skill/v1": 18,
    "yyc3-skill/v1.1": 4
  },
  "clauses_per_skill": 41,
  "clause_ids": [
    "C3.1", "C3.2", "C3.2.2", "C3.2.3", "C3.2.4", "C3.3",
    "C3.4a", "C3.4b", "C3.4c", "C4.5", "C6",
    "C-M1-01", "C-M1-02", "C-M1-03", "C-M1-04",
    "C-M2-01", "C-M2-02", "C-M2-03",
    "C-M3-01", "C-M3-02", "C-M3-03",
    "C-M4-01", "C-M4-02", "C-M4-03", "C-M4-04",
    "C-T1-01", "C-T1-02", "C-T1-03", "C-T1-04", "C-T1-05",
    "C-T2-01", "C-T2-02", "C-T2-03", "C-T2-04",
    "C-T3-01", "C-T3-02", "C-T3-03", "C-T3-04",
    "C-T4-01", "C-T4-02", "C-T4-03"
  ],
  "total_checks": 902,
  "passed": 902,
  "failed": 0,
  "failing_skills": {},
  "all_pass": true,
  "p0_issues": 0,
  "p1_issues": 0,
  "p2_issues": 0,
  "changelog_v3": "显式分节锚点 + M/T 条款校验 + schema v1.1 支持"
}
```

### 5.2 compliance-ledger.md v3 格式

```markdown
# 合规校验台账（v3 显式分节 + M/T 扩展版，自动生成）

> 校验时间：2026-XX-XX · 校验器：audit_skills.py v3 · 技能数：22 · 条款数：41/技能

## 一、总体统计

| 指标 | 值 |
| ---- | -- |
| 校验技能数 | 22 |
| 每技能校验项 | 41 |
| 总校验项 | 902 |
| 通过 | 902 |
| 不通过 | 0 |
| P0 问题 | 0 |
| P1 问题 | 0 |
| P2 问题 | 0 |

## 二、技能校验结果

| skill.id | C3.1 | C3.2 | ... | C-M4-04 | C-T4-03 | 结论 |
|----------|------|------|-----|---------|---------|------|
| S-00-001 | ✅ | ✅ | ... | N/A | N/A | PASS |
| ... | ... | ... | ... | ... | ... | ... |

## 三、M/T 条款专项统计

### 多模态条款（M 系列）
| 条款 | 适用技能数 | 通过 | 不通过 |
|------|-----------|------|--------|
| C-M1-01~04 | 4 | 4 | 0 |
| C-M2-01~03 | 4 | 4 | 0 |
| C-M3-01~03 | 4 | 4 | 0 |
| C-M4-01~04 | 4 | 4 | 0 |

### 工具调用条款（T 系列）
| 条款 | 适用技能数 | 通过 | 不通过 |
|------|-----------|------|--------|
| C-T1-01~05 | 8 | 8 | 0 |
| C-T2-01~04 | 8 | 8 | 0 |
| C-T3-01~04 | 8 | 8 | 0 |
| C-T4-01~03 | 8 | 8 | 0 |
```

---

## 六、开发任务分解

### 6.1 开发阶段

| 阶段 | 任务 | 周期 | 交付物 |
| ---- | ---- | ---- | ------ |
| 1 | 锚点解析函数 section_v3() 开发 | W5-W6 | 函数 + 单元测试 |
| 2 | 元数据 v1.1 校验逻辑开发 | W5-W6 | validate_v1_1() 函数 |
| 3 | M 系列校验项实现（14 项） | W7-W8 | C-M1~M4 校验函数 |
| 4 | T 系列校验项实现（16 项） | W7-W8 | C-T1~T4 校验函数 |
| 5 | 输出格式 v3 适配 | W7-W8 | JSON + Markdown 格式更新 |
| 6 | 集成测试 + v1.0.0 回归验证 | W9-W10 | 测试报告 |
| 7 | v1.0.0 Skill 锚点迁移 | W11-W12 | 22 件 SKILL.md 补充锚点 |
| 8 | v3 正式上线 | W13 | audit_skills.py v3 替换 v2 |

### 6.2 文件结构

```
compliance/
├── audit_skills.py              # v2（保留，备份为 audit_skills_v2.py）
├── audit_skills_v2.py           # v2 备份
├── audit_skills_v3.py           # v3（新开发）
├── audit_v3_replay.py           # v3 回归测试脚本（新开发）
└── audit-result.json            # v3 输出（替换 v2 输出）
```

### 6.3 测试策略

| 测试类型 | 方法 | 通过标准 |
| -------- | ---- | -------- |
| 单元测试 | 每个校验函数独立测试 | 函数级 100% 通过 |
| 集成测试 | 22 件 v1.0.0 Skill 全量校验 | v2 既有校验项无回归 |
| 兼容性测试 | v1.0.0 元数据（无 v1.1 字段） | 不报错，默认值生效 |
| 锚点测试 | 有/无锚点的 SKILL.md 分别测试 | 锚点优先 + 标题兜底正确 |
| M/T 测试 | 构造含/不含 M/T 字段的测试用例 | 校验项正确触发 |

---

## 七、风险与应对

| 风险 | 概率 | 影响 | 应对 |
| ---- | ---- | ---- | ---- |
| 锚点迁移工作量大 | 中 | 中 | 分批迁移，v3 支持标题兜底 |
| M/T 校验项误报 | 中 | 中 | 测试用例覆盖 + 灰度运行 |
| v2 回归失败 | 低 | 高 | v3 保留 v2 逻辑，仅扩展不修改 |
| schema 版本路由错误 | 低 | 中 | 单元测试覆盖两种 schema |

---

**规格状态**: ✅ 设计完成，待开发
**开发周期**: W5-W6 设计 → W7-W8 开发 → W9-W10 测试 → W13 上线
**主责**: 外部工程师（开发）+ 格物·宗师（校验项验证）
**协助**: 元启·天枢（规范对齐）
