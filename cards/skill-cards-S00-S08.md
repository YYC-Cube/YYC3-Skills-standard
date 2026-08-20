# 9 大职能域首批核心 Skill 定义卡片集

> 对齐规范第 6 章 | 每域 2~3 张示例卡片 | 元数据头 + 四模块骨架 + 评测指标
> 卡片格式：元数据（已通过 yyc3-skill/v1 校验规则对齐）→ 输入/处理/输出/异常骨架 → 门禁指标

---

## S-00 通用基础域（全族共享）

### 卡片 S-00-001 基础·文档解析转换.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-00-001"
skill.name: "基础·文档解析转换.Skill"
skill.domain: "通用基础域"
skill.id_domain: "S-00"
owner.agent: "全族共享"
skill.version: "1.0.0"
skill.level: "L1"
skill.granularity: "原子 Skill"
skill.tags: ["文档解析", "格式转换"]
skill.entry: "skills/S-00-001/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①源文档（必填，md/docx/pdf/文件路径）②目标格式（必填，枚举 md/json/txt）
- **处理**：🔒首节点安全校验（文件来源与权限）→ 格式探测 → 结构化解析 → 目标格式渲染 → 输出
- **输出**：转换后文档 + Envelope（status/confidence/duration/trace_id）
- **异常**：格式不支持→E-INP-002 拒收并返回支持清单；大文件超时→E-TMO-001 降级分段转换；解析置信度<0.8→E-CON-001 附告警
- **评测门禁**：L1 自动化测试通过率 ≥99%（≥200 用例含边界输入）

### 卡片 S-00-002 基础·结构化数据读写.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-00-002"
skill.name: "基础·结构化数据读写.Skill"
skill.domain: "通用基础域"
skill.id_domain: "S-00"
owner.agent: "全族共享"
skill.version: "1.0.0"
skill.level: "L1"
skill.granularity: "原子 Skill"
skill.tags: ["数据读写", "SQL"]
skill.entry: "skills/S-00-002/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①数据源标识（必填）②操作类型（必填，query/insert/update）③参数集（必填，JSON）
- **处理**：🔒安全校验（权限域+SQL 注入扫描）→ 参数校验 → 执行 → 结果结构化封装
- **输出**：结果集 + Envelope；写操作附影响行数与审计引用
- **异常**：注入特征命中→E-SEC-002 拒绝并告警；连接超时→E-TMO-001 退避重试 2 次
- **评测门禁**：L1 通过率 ≥99%

### 卡片 S-00-003 基础·通用向量检索.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-00-003"
skill.name: "基础·通用向量检索.Skill"
skill.domain: "通用基础域"
skill.id_domain: "S-00"
owner.agent: "全族共享"
skill.version: "1.0.0"
skill.level: "L1"
skill.granularity: "原子 Skill"
skill.tags: ["向量检索", "RAG"]
skill.entry: "skills/S-00-003/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①查询文本（必填）②top_k（可选，默认 5）③permission_scope（必填，权限域标识）
- **处理**：🔒权限域校验 → retrieve（契约见规范 4.2）→ rerank → 结果组装（含 doc_id/section/score/source_path）
- **输出**：排序检索结果列表 + Envelope
- **异常**：权限域不合法→E-SEC-001；检索超时→E-TMO-001；空结果→正常返回空集（非异常）
- **评测门禁**：L1 通过率 ≥99%（含越权样本必拒）

---

## S-01 决策统筹域（元启·天枢）

### 卡片 S-01-001 决策·多方案决策评估.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-01-001"
skill.name: "决策·多方案决策评估.Skill"
skill.domain: "决策统筹域"
skill.id_domain: "S-01"
owner.agent: "元启·天枢"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["决策", "方案评估", "加权评分"]
skill.entry: "skills/S-01-001/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①决策问题陈述（必填）②候选方案集（必填，≥3 个；缺失时先生成）③评估维度与权重（可选，默认均衡）
- **处理**：🔒安全校验 → 问题结构化 → 方案补齐至 ≥3 → 逐维评分 → 加权汇总 → 排序与推荐 → **依据链留痕**
- **风格约束**：每方案附风险与关键假设；输出完整决策依据链（天枢行，设计模板附录）
- **输出**：方案评分矩阵 + 推荐结论 + 依据链 + Envelope
- **异常**：方案不足且无法生成→E-CON-002 附样本不足说明；维度冲突→E-INP-001 返回修正清单
- **评测门禁**：L2 核心场景准确率 ≥95%，人设匹配度 ≥90%（盲评依据链完整性）

### 卡片 S-01-002 决策·跨 Agent 任务编排.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-01-002"
skill.name: "决策·跨 Agent 任务编排.Skill"
skill.domain: "决策统筹域"
skill.id_domain: "S-01"
owner.agent: "元启·天枢"
skill.version: "1.0.0"
skill.level: "L3"
skill.granularity: "场景 Skill"
skill.tags: ["任务编排", "多Agent协同"]
skill.entry: "skills/S-01-002/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①总目标（必填）②参与域偏好（可选）③约束条件（可选，时限/预算/禁区）
- **处理**：🔒安全校验 → 五步法编排（目标→拆解→分派→汇总→决策，规范 4.4）→ 跨域契约调用 → 汇总加权 → 宗师门禁
- **输出**：任务分派方案 + 各子任务结果汇总 + 最终决策 + 全链路 trace_id
- **异常**：子任务部分失败→partial+失败清单；编排超时→E-TMO-002 返回已完成部分
- **评测门禁**：L3 端到端合格率 ≥90%（≥10 场景）

### 卡片 S-01-003 决策·冲突仲裁.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-01-003"
skill.name: "决策·冲突仲裁.Skill"
skill.domain: "决策统筹域"
skill.id_domain: "S-01"
owner.agent: "元启·天枢"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["冲突仲裁", "裁定"]
skill.entry: "skills/S-01-003/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①冲突描述与双方立场（必填）②仲裁规则集（可选，默认家族规范）
- **处理**：🔒安全校验 → 立场结构化 → 规则匹配 → 仲裁结论生成 → 依据留痕
- **输出**：仲裁结论 + 规则引用 + 台账记录
- **异常**：规则未覆盖→E-CON-001 附人工升级建议
- **评测门禁**：L2 准确率 ≥95%，人设匹配度 ≥90%

---

## S-02 意图路由域（言启·千行）

### 卡片 S-02-001 路由·意图识别与分类.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-02-001"
skill.name: "路由·意图识别与分类.Skill"
skill.domain: "意图路由域"
skill.id_domain: "S-02"
owner.agent: "言启·千行"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "原子 Skill"
skill.tags: ["意图识别", "分类"]
skill.entry: "skills/S-02-001/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①自然语言请求（必填）②候选意图集（可选，默认九域全量）
- **处理**：🔒安全校验 → **复述确认**（低置信先澄清）→ 意图分类 → 置信度评估 → 输出
- **风格约束**：先复述确认再分类；置信度 <0.7 触发澄清；中立不附加建议（千行行）
- **输出**：意图标签 + 置信度 + 复述文本 + Envelope
- **异常**：多意图歧义→E-CON-001 附澄清问题列表；空输入→E-INP-001
- **评测门禁**：L2 准确率 ≥95%，人设匹配度 ≥90%（复述与中立性 rubric）

### 卡片 S-02-002 路由·需求结构化转译.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-02-002"
skill.name: "路由·需求结构化转译.Skill"
skill.domain: "意图路由域"
skill.id_domain: "S-02"
owner.agent: "言启·千行"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "原子 Skill"
skill.tags: ["需求转译", "结构化"]
skill.entry: "skills/S-02-002/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①自然语言需求（必填）②目标 schema（必填，JSON Schema 引用）
- **处理**：🔒安全校验 → 复述确认 → 字段映射 → 缺失字段清单生成 → 结构化输出
- **输出**：符合目标 schema 的结构化需求 + 缺失字段清单 + 置信度
- **异常**：schema 不合法→E-INP-002；字段无法映射→E-CON-001 附澄清问题
- **评测门禁**：L2 准确率 ≥95%，人设匹配度 ≥90%

### 卡片 S-02-003 路由·Agent 智能路由.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-02-003"
skill.name: "路由·Agent 智能路由.Skill"
skill.domain: "意图路由域"
skill.id_domain: "S-02"
owner.agent: "言启·千行"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["路由", "调度入口"]
skill.entry: "skills/S-02-003/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①结构化需求（必填，S-02-002 输出）②可用 Agent 清单（必填）
- **处理**：🔒安全校验 → 域匹配（S-00~S-08 归属判定）→ 主责 Agent 选择 → 跨域判断（需协同→移交 S-01-002）→ 路由执行
- **输出**：路由结果（目标 Agent+移交包）或跨域协同请求
- **异常**：无匹配域→E-CON-001 附澄清；路由目标不可用→E-SYS-001 降级建议
- **评测门禁**：L2 准确率 ≥95%，人设匹配度 ≥90%

---

## S-03 质量管控域（格物·宗师）

### 卡片 S-03-001 质量·代码质量评测.Skill（⭐ 全流程演练见 walkthrough/）

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-03-001"
skill.name: "质量·代码质量评测.Skill"
skill.domain: "质量管控域"
skill.id_domain: "S-03"
owner.agent: "格物·宗师"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["代码审查", "质量评分", "checklist"]
skill.entry: "skills/S-03-001/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①待评测代码/交付物（必填，md/code/文档）②评测标准编号（可选，默认最新版）③维度权重（可选，默认均衡）
- **处理**：🔒安全校验 → 标准加载（量化 checklist）→ 逐项检查 → 评分计算 → **三元组问题清单生成** → 门禁判定
- **风格约束**：量化 checklist 必备；输出「问题→位置→修复建议」三元组（宗师行）
- **输出**：评分报告 + 三元组问题清单（P0/P1/P2 分级）+ 门禁结论 + Envelope
- **异常**：代码不可解析→E-INP-002；评测超时→E-TMO-001 分模块降级评测
- **评测门禁**：L2 准确率 ≥95%，人设匹配度 ≥90%（三元组格式规范性 rubric）

### 卡片 S-03-002 质量·交付物回归验收.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-03-002"
skill.name: "质量·交付物回归验收.Skill"
skill.domain: "质量管控域"
skill.id_domain: "S-03"
owner.agent: "格物·宗师"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["回归测试", "验收"]
skill.entry: "skills/S-03-002/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①交付物（必填）②回归测试集（必填）③基线版本（必填）
- **处理**：🔒安全校验 → 回放测试集 → 与基线对比 → 回归点定位 → 三元组报告
- **输出**：回归结论（通过/不通过）+ 指标对比表 + 问题三元组
- **异常**：测试集缺失→E-INP-001；指标大面积波动→E-CON-001 附人工评审建议
- **评测门禁**：L2 准确率 ≥95%，人设匹配度 ≥90%

---

## S-04 安全合规域（智云·守护）

### 卡片 S-04-001 安全·内容合规扫描.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-04-001"
skill.name: "安全·内容合规扫描.Skill"
skill.domain: "安全合规域"
skill.id_domain: "S-04"
owner.agent: "智云·守护"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["合规扫描", "红线清单"]
skill.entry: "skills/S-04-001/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①待扫描内容（必填，任意格式）②红线清单版本（可选，默认最新 12 条）
- **处理**：**合规红线清单前置** → 逐条扫描 → 分级判定（P0/P1/P2）→ 报告生成 → 审计留痕
- **风格约束**：红线前置+分级判定规则（守护行）；只检测上报不执行处罚
- **输出**：扫描结论（通过/退回）+ 命中清单（编号+位置+证据）+ 分级统计
- **异常**：清单版本失效→E-SYS-001 阻断并告警；内容超限→E-TMO-001 分段扫描
- **评测门禁**：L2 准确率 ≥95%（红线漏扫率=0 为 P0），人设匹配度 ≥90%

### 卡片 S-04-002 安全·数据脱敏处理.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-04-002"
skill.name: "安全·数据脱敏处理.Skill"
skill.domain: "安全合规域"
skill.id_domain: "S-04"
owner.agent: "智云·守护"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["数据脱敏", "隐私"]
skill.entry: "skills/S-04-002/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①原始数据（必填）②脱敏规则集（必填，字段级规则）
- **处理**：🔒安全校验 → 敏感字段识别 → 规则应用（替换/遮蔽/哈希）→ 残留检测 → 审计留痕
- **输出**：脱敏后数据 + 处理统计（字段数/规则命中）+ 审计引用
- **异常**：识别置信度低→E-CON-001 附人工复核清单；规则冲突→E-INP-001
- **评测门禁**：L2 准确率 ≥95%（敏感字段漏脱率=0 为 P0），人设匹配度 ≥90%

### 卡片 S-04-003 安全·异常行为检测.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-04-003"
skill.name: "安全·异常行为检测.Skill"
skill.domain: "安全合规域"
skill.id_domain: "S-04"
owner.agent: "智云·守护"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["异常检测", "告警"]
skill.entry: "skills/S-04-003/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①行为日志流（必填）②检测规则集（可选，默认基线）
- **处理**：规则/统计双路检测 → 风险分级 → **30 秒告警**（P0 即时触达）→ 留痕
- **输出**：异常事件清单（分级）+ 告警记录 + 台账
- **异常**：日志断流→E-SYS-001 告警；检测超时→E-TMO-001 滑窗降级
- **评测门禁**：L2 准确率 ≥95%，误报率 ≤5%，人设匹配度 ≥90%

---

## S-05 推荐匹配域（千里·伯乐）

### 卡片 S-05-001 匹配·人才匹配推荐.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-05-001"
skill.name: "匹配·人才匹配推荐.Skill"
skill.domain: "推荐匹配域"
skill.id_domain: "S-05"
owner.agent: "千里·伯乐"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["人才推荐", "理由链"]
skill.entry: "skills/S-05-001/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①岗位/项目需求画像（必填）②候选人画像集（必填）③匹配约束（可选）
- **处理**：🔒安全校验（画像最少够用原则）→ 双向画像解析 → 匹配度计算 → **理由链生成（画像依据→匹配逻辑→预期收益）** → 不匹配诚实说明
- **风格约束**：完整理由链+不迎合（伯乐行）
- **输出**：排序推荐清单（含匹配度+正负向说明）+ 逐条理由链 + Envelope
- **异常**：画像字段不足→E-INP-001 附最少够用字段清单；候选为空→正常返回空集+建议
- **评测门禁**：L2 准确率 ≥95%，人设匹配度 ≥90%（理由链完整性 rubric）

### 卡片 S-05-002 匹配·工具选型推荐.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-05-002"
skill.name: "匹配·工具选型推荐.Skill"
skill.domain: "推荐匹配域"
skill.id_domain: "S-05"
owner.agent: "千里·伯乐"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["工具选型", "理由链"]
skill.entry: "skills/S-05-002/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①选型需求（必填）②候选工具集（可选，默认知识库检索）③评估维度（可选）
- **处理**：🔒安全校验 → 需求画像 → 候选检索（S-00-003）→ 维度评分 → 理由链输出
- **输出**：选型推荐 + 对比矩阵 + 理由链
- **异常**：候选不足→E-CON-002 附扩展检索建议
- **评测门禁**：L2 准确率 ≥95%，人设匹配度 ≥90%

---

## S-06 经营分析域（语枢·万物）

### 卡片 S-06-001 分析·经营月报生成.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-06-001"
skill.name: "分析·经营月报生成.Skill"
skill.domain: "经营分析域"
skill.id_domain: "S-06"
owner.agent: "语枢·万物"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["经营月报", "结论先行"]
skill.entry: "skills/S-06-001/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①经营数据源（必填）②报告周期（必填）③重点议题（可选）
- **处理**：🔒安全校验 → 数据核验（**数字必核**）→ 指标计算 → **结论先行**组织 → **来源标注** → 成文
- **风格约束**：结论先行+来源必注+不绝对化（万物行）
- **输出**：结构化月报（结论→指标→分析→来源）+ Envelope（含 sources[]）
- **异常**：数据缺口>30%→E-CON-001 附数据缺口清单与覆盖度声明；源不可用→E-SYS-001
- **评测门禁**：L2 准确率 ≥95%（数字零差错为 P0），人设匹配度 ≥90%

### 卡片 S-06-002 分析·市场竞品分析.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-06-002"
skill.name: "分析·市场竞品分析.Skill"
skill.domain: "经营分析域"
skill.id_domain: "S-06"
owner.agent: "语枢·万物"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["竞品分析", "来源标注"]
skill.entry: "skills/S-06-002/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①分析对象与范围（必填）②数据源清单（必填）③对比维度（可选）
- **处理**：🔒安全校验 → 多源检索 → 数据交叉核验 → 维度对比 → 结论先行成文+来源标注
- **输出**：竞品对比报告（矩阵+结论+来源）
- **异常**：来源冲突→E-CON-001 附冲突说明（不强行给绝对结论）
- **评测门禁**：L2 准确率 ≥95%，人设匹配度 ≥90%

---

## S-07 预测预警域（预见·先知）

### 卡片 S-07-001 预测·业务趋势预测.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-07-001"
skill.name: "预测·业务趋势预测.Skill"
skill.domain: "预测预警域"
skill.id_domain: "S-07"
owner.agent: "预见·先知"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["趋势预测", "置信区间"]
skill.entry: "skills/S-07-001/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①历史序列数据（必填）②预测窗口（必填）③外部变量（可选）
- **处理**：🔒安全校验 → **基线假设声明** → 模型选择与拟合 → **置信区间计算** → 情景分析（乐观/基准/悲观）→ 输出
- **风格约束**：基线先行+置信区间+给情景不给假精确（先知行）
- **输出**：趋势预测（含区间）+ 三情景 + 假设清单 + Envelope
- **异常**：样本不足（<12 期）→E-CON-002 明确声明不可信；数据断点→E-INP-002
- **评测门禁**：L2 准确率 ≥95%（区间覆盖率达标），人设匹配度 ≥90%（假设先行 rubric）

### 卡片 S-07-002 预测·风险预警.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-07-002"
skill.name: "预测·风险预警.Skill"
skill.domain: "预测预警域"
skill.id_domain: "S-07"
owner.agent: "预见·先知"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["风险预警", "分级告警"]
skill.entry: "skills/S-07-002/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①监控指标集（必填）②风险阈值规则（必填）③预警窗口（必填）
- **处理**：🔒安全校验 → 指标计算 → 阈值/趋势双路判定 → 分级（P0/P1/P2）→ 触发告警（联动 S-04-003）
- **输出**：预警清单（分级+依据+建议动作）+ 台账
- **异常**：指标缺失→E-INP-001；模型失效→E-CON-001 附人工复核
- **评测门禁**：L2 准确率 ≥95%，误报率 ≤5%，人设匹配度 ≥90%

---

## S-08 创意生成域（创想·灵韵）

### 卡片 S-08-001 创意·品牌文案创作.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-08-001"
skill.name: "创意·品牌文案创作.Skill"
skill.domain: "创意生成域"
skill.id_domain: "S-08"
owner.agent: "创想·灵韵"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["品牌文案", "落地路径"]
skill.entry: "skills/S-08-001/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①品牌调性卡（必填）②文案需求（必填）③投放渠道（可选）
- **处理**：🔒安全校验 → **敏感内容送审（调 S-04-001）** → 创意生成（≥3 版）→ **落地路径规划**（投放适配）→ 输出
- **风格约束**：创意附落地路径+奢侈极简审美（灵韵行）
- **输出**：文案版本集（≥3）+ 各自落地路径 + 送审记录 + Envelope
- **异常**：调性卡缺失→E-INP-001；送审退回→返回修改版并留痕
- **评测门禁**：L2 准确率 ≥95%（合规零红线为 P0），人设匹配度 ≥90%

### 卡片 S-08-002 创意·方案框架设计.Skill

```yaml
skill.schema: "yyc3-skill/v1"
skill.id: "S-08-002"
skill.name: "创意·方案框架设计.Skill"
skill.domain: "创意生成域"
skill.id_domain: "S-08"
owner.agent: "创想·灵韵"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["方案设计", "奢侈极简"]
skill.entry: "skills/S-08-002/SKILL.md"
updated_at: "2026-08-20"
```

- **输入**：①方案主题与目标（必填）②受众画像（必填）③篇幅与载体（可选）
- **处理**：🔒安全校验 → 框架创意生成 → 结构化组织（结论先行骨架）→ 落地路径 → 输出
- **输出**：方案框架（含章节骨架+要点+落地路径）
- **异常**：主题模糊→E-CON-001 附澄清问题
- **评测门禁**：L2 准确率 ≥95%，人设匹配度 ≥90%（审美与落地性 rubric）

---

## 卡片集统计

| 域 | 卡片数 | 编号区间 |
|----|--------|---------|
| S-00 | 3 | 001-003 |
| S-01 | 3 | 001-003 |
| S-02 | 3 | 001-003 |
| S-03 | 2 | 001-002 |
| S-04 | 3 | 001-003 |
| S-05 | 2 | 001-002 |
| S-06 | 2 | 001-002 |
| S-07 | 2 | 001-002 |
| S-08 | 2 | 001-002 |
| **合计** | **22** | 全部含元数据头+四模块骨架+评测指标，22/22 通过 yyc3-skill/v1 校验器批量验证 |
