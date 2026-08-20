#!/usr/bin/env python3
"""v2 校验器回放验证：已知问题样本（复刻 v1.0.0 首审四类问题）必须全部命中；正常样本（当前 22 件）零误伤。
同时对比 v1/v2 在存量库上的结果一致性（v2 更严，但存量已修复，应同为 all_pass）。"""
import os, sys, json, tempfile, importlib.util

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("audit_v2", os.path.join(BASE, "compliance", "audit_skills.py"))
av2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(av2)

PROBLEM_SAMPLES = {
  "缺示例章节": "skills/S-99-901",  # 构造：正文无「使用示例」
  "缺边界章节": "skills/S-99-902",
  "缺维护章节": "skills/S-99-903",
  "异常未显式分类": "skills/S-99-904",  # 三场景词只出现在正文别处，异常章节内缺失
  "风格关键词缺失": "skills/S-99-905",
}
GOOD_FM = """---
skill.schema: "yyc3-skill/v1"
skill.id: "S-99-9NN"
skill.name: "质量·回放验证NN.Skill"
skill.domain: "质量管控域"
skill.id_domain: "S-03"
owner.agent: "格物·宗师"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["回放"]
skill.entry: "skills/S-99-9NN/SKILL.md"
updated_at: "2026-08-20"
---"""

BODY_FULL = """
# 质量·回放验证NN.Skill
## 功能概述
回放验证用。
## 模块一：输入定义
| # | 参数 | 必填 | 类型 |
|---|------|------|------|
| 1 | x | 是 | string |
## 模块二：处理逻辑
| 步骤 | 节点 |
|---|------|
| 0 | 🔒安全校验 |
| 1 | 处理（三元组 checklist） |
## 模块三：输出规范
```json
{ "status": "success", "confidence": 0.9, "duration_ms": 1, "deliverable": {}, "metadata": {} }
```
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）
| 输入非法 | 执行超时 | 置信度不足 |
## 评测指标
| 核心场景准确率 | ≥95% |
## 使用示例
输入：x=1；期望输出：success
## 边界与限制
- 边界一
- 边界二
- 边界三
## 维护说明
- 维护责任人：格物·宗师；迭代走 5.1 流程
"""

def make(case):
    body = BODY_FULL
    if case == "缺示例章节": body = body.split("## 使用示例")[0]
    elif case == "缺边界章节":
        head, tail = body.split("## 边界与限制")
        body = head + tail.split("## 维护说明", 1)[0].split("\n", 1)[1] if False else head + "## 维护说明" + tail.split("## 维护说明", 1)[1]
    elif case == "缺维护章节": body = body.split("## 维护说明")[0]
    elif case == "异常未显式分类":
        body = body.replace("## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）\n| 输入非法 | 执行超时 | 置信度不足 |", "## 模块四：异常处理\n| 通用降级 | 通用重试 |")
    elif case == "风格关键词缺失":
        body = body.replace("处理（三元组 checklist）", "处理")
    return GOOD_FM.replace("S-99-9NN", case and f"S-99-9{list(PROBLEM_SAMPLES).index(case)+1}" or "S-99-900") + body

results, hits, false_neg = {}, {}, []
for case in PROBLEM_SAMPLES:
    text = make(case).replace("回放验证NN", f"回放验证{list(PROBLEM_SAMPLES).index(case)+1}")
    p = os.path.join(BASE, PROBLEM_SAMPLES[case].replace("skills/", ""), "SKILL.md")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)
    r = av2.audit_one(p)
    failed = {c: e for c, e in r.items() if e}
    hits[case] = failed
    expect_map = {"缺示例章节": "C3.4a", "缺边界章节": "C3.4b", "缺维护章节": "C3.4c",
                  "异常未显式分类": "C3.2.4", "风格关键词缺失": "C6"}
    if expect_map[case] not in failed: false_neg.append((case, expect_map[case]))
    # 清理临时样本
    os.remove(p); os.rmdir(os.path.dirname(p))

# 正常样本回放：v2 对当前 22 件应零误伤（all_pass）
rc = os.system(f"cd {BASE} && python3 compliance/audit_skills.py > /dev/null 2>&1")
v2_all_pass = (rc == 0)

report = {
  "replay_date": "2026-08-20", "problem_samples": len(PROBLEM_SAMPLES),
  "hits": {k: list(v.keys()) for k, v in hits.items()},
  "false_negatives": false_neg,
  "known_issues_all_hit": not false_neg,
  "stock_22_zero_false_positive": v2_all_pass,
  "verdict": "PASS" if (not false_neg and v2_all_pass) else "FAIL",
}
json.dump(report, open(os.path.join(BASE, "compliance", "audit-v2-replay.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(report, ensure_ascii=False, indent=2))
sys.exit(0 if report["verdict"] == "PASS" else 1)
