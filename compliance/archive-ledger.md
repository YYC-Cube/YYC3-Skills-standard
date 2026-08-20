# v1.0.0 合规验收 · 证据归档台账

> 归档日期：2026-08-20 · 归档人：格物·宗师（执行）· 元启·天枢（登记）· 本台账与文件一一对应，任一结论可回溯

## 一、证据目录（archive-v1.0.0/）

| 编号 | 证据文件 | 类型 | 对应结论 | 生成工具 |
|------|---------|------|---------|---------|
| E-01 | audit-result.json（v2 终版快照） | 全量校验输出 | 22×11=242 检查全 PASS（含 v2 前置条款） | audit_skills.py v2 |
| E-02 | compliance-ledger.md（终版快照） | 全量校验台账 | 逐技能×逐条款 PASS 记录 | audit_skills.py v2 |
| E-03 | fix-closure-log.md | 修复闭环记录 | v1 审计三轮闭环 132→4→0 | 人+batch_fix.py |
| E-04 | sampling-records.json | 抽检留档 | 两轮 8 件抽检（36% 覆盖）全 PASS | sampling_test.py + sampling_supplement.py |
| E-05 | audit-v2-replay.json | 校验器回归验证 | 已知问题 5/5 命中、存量零误伤 | audit_v2_replay.py |
| E-06 | gate-drill-record.json | 门禁演练记录 | 前置门禁拦截→修复→放行闭环 | gate_drill.py |
| E-07 | clause-coverage-matrix.md | 条款覆盖对照 | 20 组条款三列映射 + 九域反向抽查 9/9 | 人工整理 |
| E-08 | walkthrough/skill-walkthrough-S-03-001.md | 全流程演练 | 模板可用性验证（含反向用例） | — |
| E-09 | final-acceptance-report-2026-08-20.md | 结项报告 | 正式关闭声明与验收清单确认 | — |
| E-10 | quarterly-report-template（内嵌于 mechanism 文档） | 季度报告模板 | 常态巡检就绪 | — |
| E-11 | v110-research-charter.md | v1.1.0 预研报告 | 多模态/工具调用标准草案 + 性能维度 | — |

## 二、追溯路径示例（任选三条）

1. 「22 技能全达标」→ E-01（audit-result.json: all_pass=true, failed=0）→ 可重跑命令：`python3 compliance/audit_skills.py`
2. 「高风险抽检 PASS」→ E-04（records[] 后 3 条：S-04-001/S-08-001/S-06-001，含完整输入输出）→ 复跑：`python3 compliance/sampling_supplement.py`（幂等合并）
3. 「四类问题已前置拦截」→ E-05（hits 明细）+ E-06（drill_verdict=PASS）→ 复跑：`python3 compliance/audit_v2_replay.py && python3 compliance/gate_drill.py`

## 三、归档快照说明

archive-v1.0.0/ 内为结项时刻的不可变快照；活文件仍在 compliance/ 原位（后续巡检会更新活文件，快照保持结项状态）。校验和登记见 manifest.json。
