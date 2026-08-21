<!--
  file: audit-skills-v3-development-plan-2026-08-21.md
  description: 校验器 v3 开发任务分解（八阶段细分）
  author: 外部工程师（开发）+ 元启·天枢（规范对齐）
  version: v1.0.0
  created: 2026-08-21
  updated: 2026-08-21
  status: draft
  tags: [v1.1.0],[auditor-v3],[development-plan],[task-breakdown]
-->

# 校验器 v3 开发任务分解（八阶段细分）

> 依据：校验器 v3 开发规格（audit-skills-v3-spec-2026-08-21.md）
> 性质：开发任务执行计划，W5-W6 设计已完成，W7-W8 配合 v1.1.0 立项同步启动开发
> 开发周期：W7-W8 启动 → W13 上线

---

## 一、开发阶段总览

| 阶段 | 任务 | 周期 | 交付物 | 状态 |
| ---- | ---- | ---- | ------ | ---- |
| 1 | 锚点解析函数 section_v3() 开发 | W7-W8 | 函数 + 单元测试 | ⬜ |
| 2 | 元数据 v1.1 校验逻辑开发 | W7-W8 | validate_v1_1() 函数 | ⬜ |
| 3 | M 系列校验项实现（14 项） | W9-W10 | C-M1~M4 校验函数 | ⬜ |
| 4 | T 系列校验项实现（16 项） | W9-W10 | C-T1~T4 校验函数 | ⬜ |
| 5 | 输出格式 v3 适配 | W11 | JSON + Markdown 格式更新 | ⬜ |
| 6 | 集成测试 + v1.0.0 回归验证 | W11-W12 | 测试报告 | ⬜ |
| 7 | v1.0.0 Skill 锚点迁移 | W11-W12 | 22 件 SKILL.md 补充锚点 | ⬜ |
| 8 | v3 正式上线 | W13 | audit_skills_v3.py 替换 v2 | ⬜ |

---

## 二、阶段 1：锚点解析函数开发（W7-W8）

### 2.1 任务目标

开发 `section_v3(text, anchor_name)` 函数，实现 HTML 注释锚点优先解析，标题正则兜底。

### 2.2 任务分解

| 子任务 | 说明 | 输出 |
| ------ | ---- | ---- |
| 1.1 锚点正则设计 | `<!--\s*SECTION:xxx\s*-->\s*\n(.*?)(?=<!--\s*SECTION:|\Z)` | 正则模式 |
| 1.2 锚点解析实现 | 优先方案：HTML 注释锚点 | section_v3() 函数 |
| 1.3 标题兜底实现 | 兜底方案：7 个标准章节的标题正则映射 | title_map 字典 |
| 1.4 单元测试 | 有锚点/无锚点/锚点错误/混合场景 4 类测试 | test_section_v3.py |
| 1.5 兼容性验证 | v1.0.0 现有 22 件 SKILL.md 全部正确解析 | 兼容性报告 |

### 2.3 验收标准

- [ ] section_v3() 函数实现完成
- [ ] 7 个标准锚点全部支持
- [ ] 4 类单元测试 100% 通过
- [ ] v1.0.0 现有 22 件 SKILL.md（无锚点）通过标题兜底正确解析

### 2.4 交付物

- `compliance/audit_v3/section_v3.py`（函数实现）
- `compliance/audit_v3/test_section_v3.py`（单元测试）
- `compliance/audit_v3/v1-compat-report.json`（兼容性报告）

---

## 三、阶段 2：元数据 v1.1 校验逻辑开发（W7-W8）

### 3.1 任务目标

开发 `validate_v1_1(frontmatter)` 函数，根据 schema 版本路由到 v1.0.0 或 v1.1.0 校验逻辑。

### 3.2 任务分解

| 子任务 | 说明 | 输出 |
| ------ | ---- | ---- |
| 2.1 schema 版本路由 | 根据 `skill.schema` 字段路由 | validate_metadata_v3() 函数 |
| 2.2 v1.0.0 校验保留 | 调用现有 validate_metadata.py 的 validate() | 集成代码 |
| 2.3 v1.1.0 扩展校验 | validate_modalities() + validate_tools() + validate_resource_budget() + validate_concurrency() | 4 个子函数 |
| 2.4 单元测试 | v1.0.0/v1.1.0/未知 schema 三类测试 | test_validate_v3.py |

### 3.3 验收标准

- [ ] validate_v1_1() 函数实现完成
- [ ] schema 版本路由正确（v1/v1.1/未知）
- [ ] v1.0.0 既有字段校验无回归
- [ ] v1.1.0 新增字段校验正确触发

### 3.4 交付物

- `compliance/audit_v3/validate_metadata_v3.py`（函数实现）
- `compliance/audit_v3/test_validate_v3.py`（单元测试）

---

## 四、阶段 3：M 系列校验项实现（W9-W10）

### 4.1 任务目标

实现 M-1~M-4 条款的 14 项校验函数。

### 4.2 任务分解

| 条款 | 校验项 | 函数 | 说明 |
| ---- | ------ | ---- | ---- |
| M-1 | C-M1-01~04 | validate_M1(fm, text) | modalities 字段 + 质量基线 |
| M-2 | C-M2-01~03 | validate_M2(fm, text) | 降级链 + 错误码 |
| M-3 | C-M3-01~03 | validate_M3(fm, text) | generation_provenance + 脱敏 |
| M-4 | C-M4-01~04 | validate_M4(fm, text) | 双向扫描 + AUDIT 日志（P0） |

### 4.3 验收标准

- [ ] 14 项校验函数全部实现
- [ ] 每项校验返回 P0/P1/P2 级别问题
- [ ] 测试用例覆盖（含/不含 M 字段、合法/非法值）

### 4.4 交付物

- `compliance/audit_v3/validate_M.py`
- `compliance/audit_v3/test_validate_M.py`

---

## 五、阶段 4：T 系列校验项实现（W9-W10）

### 5.1 任务目标

实现 T-1~T-4 条款的 16 项校验函数。

### 5.2 任务分解

| 条款 | 校验项 | 函数 | 说明 |
| ---- | ------ | ---- | ---- |
| T-1 | C-T1-01~05 | validate_T1(fm, text) | tools 字段 + 风险级别约束（P0） |
| T-2 | C-T2-01~04 | validate_T2(fm, text) | 超时预算 + 计算规则 |
| T-3 | C-T3-01~04 | validate_T3(fm, text) | 部分失败语义 + 补偿动作（P0） |
| T-4 | C-T4-01~03 | validate_T4(fm, text) | 幂等性 + 重试约束（P0） |

### 5.3 验收标准

- [ ] 16 项校验函数全部实现
- [ ] 4 项 P0 校验项（C-T1-05, C-T3-03, C-T4-01, C-T4-02）正确触发
- [ ] 测试用例覆盖

### 5.4 交付物

- `compliance/audit_v3/validate_T.py`
- `compliance/audit_v3/test_validate_T.py`

---

## 六、阶段 5：输出格式 v3 适配（W11）

### 6.1 任务目标

更新 audit-result.json 和 compliance-ledger.md 输出格式为 v3。

### 6.2 任务分解

| 子任务 | 说明 | 输出 |
| ------ | ---- | ---- |
| 5.1 audit-result.json v3 格式 | schema: yyc3-audit/v3 + 41 条款字段 | JSON 模板 |
| 5.2 compliance-ledger.md v3 格式 | 总体统计 + M/T 专项统计 | Markdown 模板 |
| 5.3 HTML 报告生成（可选） | 可读性报告 | HTML 模板 |

### 6.3 验收标准

- [ ] JSON 输出符合 yyc3-audit/v3 schema
- [ ] Markdown 台账含 M/T 专项统计
- [ ] 输出可被下游工具解析

### 6.4 交付物

- `compliance/audit_v3/format_v3.py`
- `compliance/audit_v3/test_format_v3.py`

---

## 七、阶段 6：集成测试 + 回归验证（W11-W12）

### 7.1 任务目标

v3 校验器集成测试 + v1.0.0 现有 22 件 Skill 零回归验证。

### 7.2 任务分解

| 子任务 | 说明 | 输出 |
| ------ | ---- | ---- |
| 6.1 集成测试 | section_v3 + validate_v3 + M + T + format 全链路 | 集成测试报告 |
| 6.2 v1.0.0 回归验证 | 22 件 v1.0.0 Skill 全量校验 | 回归测试报告 |
| 6.3 v2 并行对比 | v2 与 v3 结果对比 | 对比报告 |
| 6.4 兼容性测试 | v1.0.0 元数据（无 v1.1 字段）通过校验 | 兼容性报告 |

### 7.3 验收标准

- [ ] v2 既有 11 项校验零回归（22 件全 PASS）
- [ ] M/T 条款对 v1.0.0 Skill 不误报（默认值生效）
- [ ] v2 与 v3 结果对比：v2 既有校验项 100% 一致

### 7.4 交付物

- `compliance/audit_v3/integration-test-report.json`
- `compliance/audit_v3/regression-test-report.json`
- `compliance/audit_v3/v2-v3-comparison.json`

---

## 八、阶段 7：v1.0.0 Skill 锚点迁移（W11-W12）

### 8.1 任务目标

22 件 v1.0.0 Skill 的 SKILL.md 补充 HTML 注释锚点。

### 8.2 任务分解

| 子任务 | 说明 | 输出 |
| ------ | ---- | ---- |
| 7.1 锚点模板生成 | 7 个标准锚点的插入模板 | 模板文件 |
| 7.2 分批迁移 | 22 件分 3 批（8+8+6）迁移 | 22 件 SKILL.md 更新 |
| 7.3 迁移验证 | 锚点解析正确率 100% | 验证报告 |
| 7.4 v2 校验回归 | 迁移后 v2 校验仍全 PASS | 回归报告 |

### 8.3 迁移批次

| 批次 | 周期 | Skill 范围 | 数量 |
| ---- | ---- | ---------- | ---- |
| 1 | W11 上半 | S-00-001~003, S-01-001~003, S-02-001, S-02-002 | 8 |
| 2 | W11 下半 | S-02-003, S-03-001~002, S-04-001~003, S-05-001, S-05-002 | 8 |
| 3 | W12 上半 | S-06-001~002, S-07-001~002, S-08-001~002 | 6 |

### 8.4 验收标准

- [ ] 22 件 SKILL.md 全部补充 7 个标准锚点
- [ ] 锚点解析正确率 100%
- [ ] v2 校验零回归

### 8.5 交付物

- 22 件 SKILL.md（更新后）
- `compliance/audit_v3/anchor-migration-report.json`

---

## 九、阶段 8：v3 正式上线（W13）

### 9.1 任务目标

audit_skills_v3.py 替换 audit_skills.py（v2），v3 正式生效。

### 9.2 任务分解

| 子任务 | 说明 | 输出 |
| ------ | ---- | ---- |
| 8.1 v2 备份 | cp audit_skills.py audit_skills_v2.py | v2 备份文件 |
| 8.2 v3 替换 | cp audit_skills_v3.py audit_skills.py | v3 上线 |
| 8.3 上线验证 | 22 件 v1.0.0 Skill 全量校验 | 上线报告 |
| 8.4 公告发布 | v1.1.0 正式发布 + v3 上线公告 | 公告 |

### 9.3 验收标准

- [ ] v2 备份完成
- [ ] v3 替换成功
- [ ] 上线后 22 件 v1.0.0 Skill 全 PASS
- [ ] v1.1.0 正式发布公告发布

### 9.4 交付物

- `compliance/audit_skills.py`（v3 替换后）
- `compliance/audit_skills_v2.py`（v2 备份）
- `compliance/announcements/v110-formal-release-announcement-2026-XX-XX.md`

---

## 十、文件结构规划

### 10.1 开发期文件结构

```
compliance/
├── audit_skills.py                 # v2（运行中，保留至 W13）
├── audit_v3/                       # v3 开发目录（W7-W12）
│   ├── section_v3.py               # 锚点解析
│   ├── validate_metadata_v3.py     # 元数据 v1.1 校验
│   ├── validate_M.py              # M 系列校验
│   ├── validate_T.py              # T 系列校验
│   ├── format_v3.py               # 输出格式 v3
│   ├── audit_skills_v3.py         # v3 主入口（集成）
│   ├── tests/                      # 单元测试目录
│   │   ├── test_section_v3.py
│   │   ├── test_validate_v3.py
│   │   ├── test_validate_M.py
│   │   ├── test_validate_T.py
│   │   └── test_format_v3.py
│   └── reports/                    # 测试报告目录
│       ├── integration-test-report.json
│       ├── regression-test-report.json
│       └── v2-v3-comparison.json
└── audit-result.json               # 输出（W13 起 v3 格式）
```

### 10.2 上线后文件结构（W13+）

```
compliance/
├── audit_skills.py                 # v3（替换后）
├── audit_skills_v2.py              # v2 备份（只读参考）
├── audit_v3/                       # 开发目录归档
└── audit-result.json               # v3 格式输出
```

---

## 十一、风险与应对

| 风险 | 概率 | 影响 | 应对 |
| ---- | ---- | ---- | ---- |
| 锚点迁移遗漏 | 中 | 中 | 分批迁移 + v3 兼容无锚点 |
| M/T 校验项误报 | 中 | 中 | 测试用例覆盖 + 灰度运行 |
| v2 回归失败 | 低 | 高 | v3 保留 v2 逻辑，仅扩展不修改 |
| schema 版本路由错误 | 低 | 中 | 单元测试覆盖两种 schema |
| 开发资源不足 | 中 | 高 | 优先级排序：阶段 1-2 优先（锚点 + 元数据） |

### 11.1 优先级排序（应对资源不足）

| 优先级 | 阶段 | 说明 |
| ------ | ---- | ---- |
| P0 | 阶段 1-2 | 锚点解析 + 元数据 v1.1 校验（基础设施） |
| P0 | 阶段 4 | T 系列校验（含 4 项 P0 强制项） |
| P1 | 阶段 3 | M 系列校验（多模态 Skill 暂未新建，可后置） |
| P1 | 阶段 6 | 集成测试 + 回归验证（质量保障） |
| P2 | 阶段 5 | 输出格式 v3 适配（v2 格式可临时兼容） |
| P2 | 阶段 7 | 锚点迁移（v3 兼容无锚点，可延后） |
| P0 | 阶段 8 | v3 正式上线（W13 必须完成） |

---

## 十二、质量保障

### 12.1 开发规范

- 每个函数须有 docstring（对齐 v1.0.0 audit_skills.py 风格）
- 每个校验项须有单元测试（覆盖率 >90%）
- 代码须通过 `python3 -m py_compile` 编译检查
- 测试须通过 `python3 -m pytest` 全部通过

### 12.2 代码审查

| 审查项 | 审查方 | 时机 |
| ------ | ------ | ---- |
| 锚点解析逻辑 | 元启·天枢 | 阶段 1 完成 |
| 元数据 v1.1 校验 | 格物·宗师 | 阶段 2 完成 |
| M 系列校验 | 格物·宗师 | 阶段 3 完成 |
| T 系列校验 | 智云·守护 | 阶段 4 完成 |
| 集成测试 | 元启·天枢 | 阶段 6 完成 |

---

**计划状态**: ✅ 任务分解完成，待 W7-W8 启动开发
**开发周期**: W7-W8（阶段 1-2）→ W9-W10（阶段 3-4）→ W11-W12（阶段 5-7）→ W13（阶段 8 上线）
**主责**: 外部工程师（开发）+ 元启·天枢（规范对齐）+ 格物·宗师（校验项验证）+ 智云·守护（T 系列审查）
