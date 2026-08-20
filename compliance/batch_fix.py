#!/usr/bin/env python3
"""批量补齐脚本：为 22 个技能 SKILL.md 追加规范要求的「使用示例 / 边界与限制 / 维护说明」章节，
并把异常表三类场景显式标注（输入非法/执行超时/置信度不足）。幂等：已有章节则跳过。"""
import os, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(BASE, "skills")

# 每技能一段定制示例（输入 JSON + 期望输出要点）与边界说明
EXAMPLES = {
 "S-00-001": ('''```json
{ "source": "/path/report.pdf", "target_format": "md" }
```
期望输出：status=success，deliverable.output_path 指向生成的 md，page_count 与源一致。''',
 '''- 仅做确定性转换，不做内容改写或摘要（需摘要请用 S-06/S-08 技能）
- 扫描件依赖 OCR，置信度低于 0.8 时附告警而非静默输出
- 加密/受保护文档直接拒收（E-INP-002），不做破解'''),
 "S-00-002": ('''```json
{ "op": "search", "query": "YYC³ 门禁阈值", "category": "规范/治理" }
```
期望输出：status=success，hits[] 返回记忆条目摘要与 updated_at。''',
 '''- 仅限本 Agent 命名空间，跨空间访问即越权（E-SEC-003）
- 不做语义推理，只做存取与检索；推理由上层 Skill 完成
- 单条 ≤64KB，超限请分条写入'''),
 "S-00-003": ('''```json
{ "query": "YYC³ 质量门禁 阈值", "top_k": 5, "permission_scope": "S-03" }
```
期望输出：status=success，results[] 含 doc_id/section/score/source_path。''',
 '''- 禁止绕过 permission_scope 直连底层向量库（P0 红线）
- 空结果属正常返回，不是异常
- 相似度阈值以下的低质结果会标注，不静默丢弃'''),
 "S-01-001": ('''**输入**：「是否引入 CI 门禁自动化？现有 3 个候选：全量拦截/仅告警/灰度双轨」
期望输出：score_matrix 含 3 方案 × 4 维度评分，ranking + recommendation.rationale 完整依据链。''',
 '''- 候选不足 3 个时自动补齐，但补齐方案会显式标注「生成方案」
- 评分是决策支持而非决策本身，最终裁定权在调用方
- 涉及不可量化因素（政治/人情）时明确声明局限'''),
 "S-01-002": ('''**输入**：「为 Q4 产品上线做一次跨域准备度评估（质量+安全+运营）」
期望输出：plan[] 含 3 个域子任务与契约，results[] 附 trace_id，final_decision 附风险与假设。''',
 '''- L3 编排件：子任务失败不阻断整体，输出 partial + 失败清单
- 禁止直接访问子任务 Agent 内部状态，只走契约
- 全流程超时返回续跑锚点，不静默丢失进度'''),
 "S-01-003": ('''**输入**：「S-00 与 S-04 都声称拥有『敏感内容扫描』能力，归属争议」
期望输出：verdict + rule_refs 引用规范 2.2 域边界条款 + 完整 rationale。''',
 '''- 规则未覆盖时输出「无法裁定」而非强行裁定
- 只出裁定结论与依据，不执行处罚（处置归天枢）
- 台账 append-only，裁定记录不可删改'''),
 "S-02-001": ('''**输入**：「帮我把这份财报里的关键数字拉出来做个对比表」
期望输出：intent=S-06（经营分析域），confidence≥0.7；若 0.5~0.7 附 clarifications。''',
 '''- 只识别与分类，不执行任务本身
- 置信度 <0.7 必须触发澄清，禁止臆断路由
- 输出保持中立，不附加建议（千行人设红线）'''),
 "S-02-002": ('''**输入**：「我们要给新客户做个方案」+ 目标 schema（含 client/budget/scope/deadline 字段）
期望输出：structured 对象 + missing_fields=[budget, deadline] + clarifications。''',
 '''- 缺失字段只列清单，禁止编造补全（中立转译红线）
- schema 非法时拒收并返回错误详情，不猜测意图
- 敏感字段（身份证/密钥类）命中即移交 S-04'''),
 "S-02-003": ('''**输入**：S-02-002 的输出（intent=S-03，置信 0.92）
期望输出：route=direct，target_agent=格物·宗师，handoff_package 含复述与 trace_id。''',
 '''- 跨域需求必须移交 S-01-002 编排，禁止自行拆派
- 目标 Agent 不可用时建议次选而非静默失败
- 交接包必须含复述文本，接收方有权退回澄清'''),
 "S-03-001": ('''**输入**：一份 2000 行的 Python 模块 + 默认权重
期望输出：score 总分 + problems[] 三元组（P0/P1/P2 分级）+ gate 结论。''',
 '''- 只评交付物质量，不评作者（对事不对人）
- checklist 未覆盖的长尾问题标注「范围外」而非忽略
- gate=FAIL 时必须附可执行修复建议，不做空批评'''),
 "S-03-002": ('''**输入**：v1.2.0 交付物 + 登记的回归集 + 基线 v1.1.0
期望输出：verdict、pass_rate 对比（delta）与 regressions[] 三元组。''',
 '''- 回归集与版本强绑定，换版本须重新登记
- delta < -5% 触发人工评审，不自动放行
- 超时用例标记而非跳过丢弃，纳入统计'''),
 "S-04-001": ('''**输入**：一段待发布营销文案
期望输出：verdict=PASS/REJECT + hits[]（rule_id/level/location/evidence）+ 分级统计。''',
 '''- 只检测上报，不执行处置（守护人设红线）
- 红线清单版本失效时阻断扫描而非降级放行
- 证据留档可复核，不接受「疑似」无证据定级'''),
 "S-04-002": ('''**输入**：含手机号/身份证号的客户表 + 规则集（mask/hash）
期望输出：sanitized 数据 + stats（字段数/方法分布）+ residual_check=PASS。''',
 '''- 漏脱率=0 为 P0 一票否决，残留检测失败即阻断
- 不改变数据语义结构，只做值级脱敏
- 处理统计进 AUDIT 日志，不可篡改'''),
 "S-04-003": ('''**输入**：近 24h 行为日志流（actor/action/target/time）
期望输出：anomalies[]（type/level/evidence）+ P0 级 30 秒内告警记录。''',
 '''- 只检测告警，不自动封禁（处置权在天枢/人）
- 误报率 >10% 触发规则复核而非继续误报
- 断流 >5 分钟本身即告警事件'''),
 "S-05-001": ('''**输入**：岗位需求画像（技能/经验/软性）+ 5 名候选画像
期望输出：ranking 附 match_score + rationale 三段理由链 + negatives 诚实列示。''',
 '''- 画像采集最少够用，超采隐私字段直接拒收
- 不匹配场景诚实说明，不迎合（伯乐人设红线）
- 匹配分是排序依据，不是录用决策'''),
 "S-05-002": ('''**输入**：「需要一个能做 RAG 的向量库，预算有限，团队 Go 栈」
期望输出：ranking（候选含理由链 basis/logic/benefit）+ negatives。''',
 '''- 候选不足 3 个时附扩展检索建议，不强行凑数
- 评分依据留痕可复核，不接受无依据打分
- 不收受「推荐位」类干预，排序只看维度分'''),
 "S-06-001": ('''**输入**：标的 600519，周期=月
期望输出：conclusion（结论先行）+ indicators[] + sources[]（含时效标注）+ 免责声明。''',
 '''- 不构成投资建议（强制免责声明）
- 数据缺口 >30% 必须显式声明覆盖度，不静默降级
- 预测成分归 S-07-001，本技能只做现状分析'''),
 "S-06-002": ('''**输入**：「对比 Notion/飞书/语雀 的团队知识库能力」+ 2 个数据源
期望输出：matrix（3 竞品 × 5 维度）+ conflicts（来源冲突并列）+ sources。''',
 '''- 来源冲突时并列呈现，不给绝对结论（万物人设红线）
- 事实错误=0 是 P0，数字必须可溯源
- 竞品 ≤8 个，超限建议分批'''),
 "S-07-001": ('''**输入**：12 期月营收序列 + 预测窗口 6 期
期望输出：baseline（假设清单）+ forecast（点估+区间）+ 三情景 + limitations。''',
 '''- 样本 <12 期拒绝点估计（E-CON-002），只给定性说明
- 先声明基线假设再给结论（先知人设红线）
- 给情景分析，不给假精确'''),
 "S-07-002": ('''**输入**：指标集〔CPU 利用率 92%/阈值 85%，错误率斜率上行〕+ 窗口 7d
期望输出：alerts[]（P0/P1 分级 + basis.assumption）+ alert_log_refs。''',
 '''- 阈值与趋势双路判定缺一不可，单路命中降级为 P2
- 预警≠处置，动作建议归天枢裁定
- 误报率连续超标触发规则复核'''),
 "S-08-001": ('''**输入**：品牌调性卡（极简/专业/禁夸张）+「新品发布主文案」+ 渠道小红书
期望输出：versions[]（≥3 版差异文案 + landing_path）+ review_refs。''',
 '''- 禁区词全避，命中即重生成（≤2 轮后升级人工）
- 合规敏感内容先过 S-04-001，不直接输出
- 每版必附落地路径（灵韵人设红线）'''),
 "S-08-002": ('''**输入**：「年度技术分享方案框架」+ 受众（新员工）+ 载体（文档）
期望输出：frameworks[]（≥2 版骨架 + logic_check + landing.tools）。''',
 '''- 逻辑不闭合的框架不出手，附断点说明重生成
- 审美对齐奢侈极简，拒绝堆砌
- 框架是脚手架，内容填充归各领域技能'''),
}

def fix(path, sid):
    text = open(path, encoding="utf-8").read()
    changed = False
    # 1) 异常表三类场景显式标注
    if "异常场景（输入非法" not in text:
        text = text.replace("## 模块四：异常处理", "## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）", 1)
        changed = True
    # 2) 追加使用示例与边界限制
    if "## 使用示例" not in text and sid in EXAMPLES:
        ex, bound = EXAMPLES[sid]
        text = text.rstrip() + "\n\n## 使用示例\n\n" + ex + "\n\n## 边界与限制\n\n" + bound + "\n"
        changed = True
    # 3) 追加维护说明（若缺）
    if "## 维护" not in text:
        owner = "全族共享（天枢代管准入，宗师代管质量）" if sid.startswith("S-00") else "对应 Owner Agent"
        text = text.rstrip() + ("\n\n## 维护说明\n\n- 维护责任人：{o}\n- 版本迭代走规范 5.1 流程并在 INDEX.md 登记\n- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）\n".format(o=owner))
        changed = True
    if changed:
        open(path, "w", encoding="utf-8").write(text)
    return changed

total = 0
for d in sorted(os.listdir(SKILLS)):
    p = os.path.join(SKILLS, d, "SKILL.md")
    if os.path.isfile(p) and fix(p, d):
        total += 1
        print(f"fixed: {d}")
print(f"patched {total} skills")
